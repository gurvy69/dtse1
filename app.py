import streamlit as st
import os
from markitdown import MarkItDown
from tempfile import NamedTemporaryFile

# -----------------------------------------------------------------------------
# Check for Colab environment and install dependencies if necessary.
# -----------------------------------------------------------------------------
try:
    import google.colab
    # Quietly install required packages for Colab.
    !pip install streamlit -q
    !pip install markitdown -q
    !pip install pypdf -q
    !pip install Pillow -q
    !pip install pytesseract -q
    print("Dependencies installed successfully.")
except ImportError:
    # This block will run if not in a Colab environment.
    # Assumes dependencies are handled by requirements.txt for local/deployment.
    pass

# -----------------------------------------------------------------------------
# Main function to run the Streamlit application.
# -----------------------------------------------------------------------------
def run_app():
    """
    Main function for the Streamlit application.
    It handles UI, file uploads, processing, preview, and download.
    """
    # 1. Configure the page and set the UI title.
    st.set_page_config(page_title="Docs to Markdown Converter", page_icon="📄")
    st.title("Docs to Markdown Converter")
    st.write("Drag and drop your Word, Excel, PowerPoint, or other files below to convert them into a single markdown text file.")
    st.write("Supported file types: `.pdf`, `.pptx`, `.docx`, `.xlsx`, `.jpg`, `.jpeg`, `.png`.")

    # 2. Handle file uploads using Streamlit's file uploader.
    uploaded_files = st.file_uploader(
        "Choose file(s)",
        type=['pdf', 'docx', 'xlsx', 'pptx', 'jpg', 'jpeg', 'png'],
        accept_multiple_files=True
    )

    # 3. Process files if they have been uploaded.
    if uploaded_files:
        # Check for large file sizes and show a warning.
        total_size_mb = sum([file.size for file in uploaded_files]) / (1024 * 1024)
        if total_size_mb > 100:
            st.warning(f"Total file size is {total_size_mb:.2f} MB. Processing might take some time or fail on memory-constrained servers.")

        with st.spinner("Converting..."):
            # Initialize MarkItDown for conversion.
            md = MarkItDown(enable_plugins=False)
            full_output_text = ""

            for uploaded_file in uploaded_files:
                try:
                    # Write the uploaded file to a temporary file for processing.
                    # This is necessary because markitdown.convert needs a file path.
                    with NamedTemporaryFile(delete=False) as temp_file:
                        temp_file.write(uploaded_file.read())
                        temp_file_path = temp_file.name

                    # Convert the file and append the content to the main output.
                    result = md.convert(temp_file_path)
                    
                    full_output_text += f"# Content from {uploaded_file.name}\n\n"
                    full_output_text += result.text_content
                    full_output_text += "\n\n"

                    # Clean up the temporary file.
                    os.unlink(temp_file_path)

                except Exception as e:
                    # Handle any errors during conversion gracefully.
                    st.error(f"Error processing '{uploaded_file.name}': {e}")
                    full_output_text += f"# Error processing {uploaded_file.name}\n\n"
                    full_output_text += f"An error occurred: {e}\n\n"
            
            st.success("Conversion complete!")
            
            # 4. Offer a download option for the full text.
            st.download_button(
                label="Download Converted Markdown File",
                data=full_output_text,
                file_name="converted_output.md",
                mime="text/markdown"
            )

            # 5. Show a rendered markdown preview in an expandable section.
            with st.expander("Rendered Preview"):
                st.markdown(full_output_text)


# -----------------------------------------------------------------------------
# Entry point for the Streamlit app.
# -----------------------------------------------------------------------------
if __name__ == '__main__':
    run_app()
