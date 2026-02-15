from app.graph.builder import build_graph

OUTPUT_PATH = "langgraph_workflow.png"


def save_graph_png():
    graph = build_graph()

    print("Generating Mermaid diagram...")

    png_bytes = graph.get_graph().draw_mermaid_png()

    with open(OUTPUT_PATH, "wb") as f:
        f.write(png_bytes)

    print(f"Graph saved to {OUTPUT_PATH}")


def display_graph():
    try:
        from IPython.display import Image, display

        graph = build_graph()
        png_bytes = graph.get_graph().draw_mermaid_png()

        display(Image(data=png_bytes))
    except ImportError:
        print("IPython not available — skipping display.")


if __name__ == "__main__":
    save_graph_png()
