"""
Utility to generate, display, and save the agentic system graph as a PNG using the builder and draw_mermaid_png.
"""
from IPython.display import Image, display
from app.graph.builder import build_graph
from pathlib import Path

# Compile the graph
app = build_graph()

# Generate the image bytes
image_bytes = app.get_graph().draw_mermaid_png()

# Display the image
display(Image(data=image_bytes))

# Save the image to a file
output_path = Path(__file__).parent.parent / "web/architecture_diagram.png"
with open(output_path, "wb") as f:
    f.write(image_bytes)
print(f"Graph image saved to {output_path}")
