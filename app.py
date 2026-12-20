import os
import re
from dotenv import load_dotenv
from fpdf import FPDF
import streamlit as st

from workflow import run_travel_plan

# Load environment variables (.env for local dev)
load_dotenv()

st.set_page_config(
    page_title="AI Multi-Agent Travel Planner",
    page_icon="🌍",
    layout="wide",
)


def _clean_for_pdf(text: str) -> str:
    """Strips emojis and unsupported characters so core Helvetica PDF fonts never crash."""
    # Replace common markdown/typographic symbols
    replacements = {
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "–": "-",
        "—": "-",
        "•": "-",
        "₹": "INR ",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Remove emojis / non-latin-1 chars
    return text.encode("latin-1", "ignore").decode("latin-1")


@st.cache_data(show_spinner=False)
def generate_pdf_bytes(title: str, full_markdown: str) -> bytes:
    """Converts the full trip plan into an in-memory PDF for st.download_button."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, _clean_for_pdf(title), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Body lines
    for raw_line in full_markdown.splitlines():
        line = _clean_for_pdf(raw_line).strip()
        if not line:
            pdf.ln(3)
            continue

        # Always reset cursor to left margin before drawing a full-width cell
        pdf.set_x(pdf.l_margin)

        if line.startswith("# "):
            pdf.set_font("Helvetica", "B", 14)
            pdf.multi_cell(0, 8, line[2:].strip(), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
        elif line.startswith("## "):
            pdf.set_font("Helvetica", "B", 12)
            pdf.multi_cell(0, 7, line[3:].strip(), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif line.startswith("### "):
            pdf.set_font("Helvetica", "B", 11)
            pdf.multi_cell(0, 6, line[4:].strip(), new_x="LMARGIN", new_y="NEXT")
        elif line.startswith(("---", "***")):
            pdf.ln(2)
            y = pdf.get_y()
            pdf.line(10, y, 200, y)
            pdf.ln(3)
        else:
            clean_line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
            clean_line = re.sub(r"__(.*?)__", r"\1", clean_line)
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(0, 5.5, clean_line, new_x="LMARGIN", new_y="NEXT")

    return bytes(pdf.output())


def build_full_export_markdown(meta: dict, result: dict) -> str:
    """Combines all 6 agent sections into a single downloadable Markdown document."""
    sections = result.get("sections", {})
    parts = [
        f"# {meta['destination']} — {meta['days']}-Day Trip Plan",
        f"- **Travel Month:** {meta['travel_month']}",
        f"- **Travelers:** {meta['travelers']}",
        f"- **Budget:** {meta['currency']} {meta['budget']}",
        f"- **Vibe:** {meta['vibe']}",
        "\n---\n",
        "## Day-by-Day Itinerary",
        result.get("final_itinerary", ""),
        "\n---\n",
        "## Budget & Logistics",
        sections.get("Budget & Logistics", ""),
        "\n---\n",
        "## Famous Spots & Instagram Hidden Gems",
        sections.get("Discovery & Hidden Gems", ""),
        "\n---\n",
        "## Food & Shopping",
        sections.get("Food & Shopping", ""),
        "\n---\n",
        "## Stays & Neighborhoods",
        sections.get("Stays & Neighborhoods", ""),
        "\n---\n",
        "## Outfits & Packing",
        sections.get("Outfits & Packing", ""),
    ]
    return "\n\n".join(parts)


# --- Header ---
st.title("🌍 Multi-Agent AI Travel Planner")
st.caption(
    "Powered by **Agno**, **Groq**, **Tavily Search**, and **Streamlit** — "
    "6 specialized agents working in parallel to plan your trip."
)

# --- Sidebar Input Form ---
with st.sidebar:
    st.header("✈️ Trip Details")

    # Optional API key check notice
    if not os.getenv("GROQ_API_KEY") or not os.getenv("TAVILY_API_KEY"):
        st.warning(
            "Missing `GROQ_API_KEY` or `TAVILY_API_KEY`. Add them to your `.env` "
            "file or Streamlit Cloud Secrets before generating."
        )

    with st.form("trip_form"):
        destination = st.text_input("Destination", placeholder="e.g., Jaipur, Rajasthan or Kyoto, Japan")
        col1, col2 = st.columns(2)
        with col1:
            days = st.number_input("Days", min_value=1, max_value=21, value=4, step=1)
        with col2:
            travelers = st.number_input("Travelers", min_value=1, max_value=20, value=2, step=1)

        travel_month = st.selectbox(
            "Travel Month",
            [
                "January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November", "December",
            ],
            index=11,
        )

        col3, col4 = st.columns([1, 2])
        with col3:
            currency = st.selectbox("Currency", ["INR", "USD", "EUR", "GBP", "JPY"])
        with col4:
            budget = st.text_input("Total Budget", value="40000")

        vibe = st.multiselect(
            "Travel Style / Vibe",
            [
                "Aesthetic & Instagrammable",
                "Hidden Gems / Offbeat",
                "Budget Backpacker",
                "Foodie & Cafés",
                "Shopping & Markets",
                "Luxury & Relaxed",
                "Culture & Heritage",
                "Adventure & Nature",
            ],
            default=["Aesthetic & Instagrammable", "Hidden Gems / Offbeat", "Foodie & Cafés"],
        )

        submitted = st.form_submit_button("Generate Trip Plan", type="primary", use_container_width=True)

# --- Workflow Execution ---
if submitted:
    if not destination.strip():
        st.error("Please enter a destination before generating your trip plan.")
    else:
        vibe_str = ", ".join(vibe) if vibe else "Balanced sightseeing and local experiences"

        with st.status("Coordinating your 6 AI travel agents...", expanded=True) as status:
            st.write("🔍 **Stage 1 (Parallel):** Discovery, Food & Shopping, Stays, and Outfits agents researching...")
            try:
                result = run_travel_plan(
                    destination=destination.strip(),
                    days=int(days),
                    travel_month=travel_month,
                    travelers=int(travelers),
                    budget=budget.strip(),
                    currency=currency,
                    vibe=vibe_str,
                )
                st.write("💰 **Stage 2:** Budget & Logistics check complete.")
                st.write("🗓️ **Stage 3:** Master Itinerary synthesized.")
                status.update(label="Your trip plan is ready!", state="complete", expanded=False)

                # Save in session state so download clicks don't clear the UI
                st.session_state["trip_result"] = result
                st.session_state["trip_meta"] = {
                    "destination": destination.strip(),
                    "days": int(days),
                    "travel_month": travel_month,
                    "travelers": int(travelers),
                    "budget": budget.strip(),
                    "currency": currency,
                    "vibe": vibe_str,
                }
            except Exception as e:
                status.update(label="Generation failed", state="error", expanded=True)
                st.error(f"An error occurred while running the agents: {e}")

# --- Display Results & Exports ---
if "trip_result" in st.session_state and "trip_meta" in st.session_state:
    result = st.session_state["trip_result"]
    meta = st.session_state["trip_meta"]
    sections = result.get("sections", {})

    # Summary strip
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Destination", meta["destination"])
    m2.metric("Duration", f"{meta['days']} Days")
    m3.metric("Travelers", meta["travelers"])
    m4.metric("Budget", f"{meta['currency']} {meta['budget']}")

    # Export Buttons
    full_md = build_full_export_markdown(meta, result)
    safe_slug = re.sub(r"[^a-zA-Z0-9]+", "_", meta["destination"].lower()).strip("_")
    pdf_bytes = generate_pdf_bytes(
        f"{meta['destination']} - {meta['days']}-Day Trip Plan",
        full_md,
    )

    d_col1, d_col2, _ = st.columns([1.2, 1.2, 4])
    with d_col1:
        st.download_button(
            label="📥 Download PDF",
            data=pdf_bytes,
            file_name=f"{safe_slug}_trip_plan.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )
    with d_col2:
        st.download_button(
            label="📄 Download Markdown",
            data=full_md.encode("utf-8"),
            file_name=f"{safe_slug}_trip_plan.md",
            mime="text/markdown",
            use_container_width=True,
        )

    st.divider()

    # Tabbed Views
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🗓️ Itinerary",
        "💰 Budget",
        "📍 Spots & IG Gems",
        "🍜 Food & Shopping",
        "🏨 Stays",
        "👗 Outfits & Packing",
    ])

    with tab1:
        st.markdown(result.get("final_itinerary", "No itinerary returned."))
    with tab2:
        st.markdown(sections.get("Budget & Logistics", "No budget breakdown returned."))
    with tab3:
        st.markdown(sections.get("Discovery & Hidden Gems", "No discovery spots returned."))
    with tab4:
        st.markdown(sections.get("Food & Shopping", "No food & shopping results returned."))
    with tab5:
        st.markdown(sections.get("Stays & Neighborhoods", "No stays returned."))
    with tab6:
        st.markdown(sections.get("Outfits & Packing", "No outfit recommendations returned."))
else:
    st.info("Fill in your trip details in the sidebar and click **Generate Trip Plan** to launch the agents.")