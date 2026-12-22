import base64
from typing import Union
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


def load_css(file_path: Union[str, Path]) -> None:
    file_path = Path(file_path)
    css = file_path.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def inject_local_font(font_path: Union[str, Path], font_name: str) -> None:
    font_path = Path(font_path)
    extension = font_path.suffix.lower().lstrip(".")
    font_format = {"otf": "opentype", "ttf": "truetype"}.get(extension, extension)
    mime_type = {"otf": "font/otf", "ttf": "font/ttf"}.get(
        extension, f"font/{extension}"
    )
    encoded_font = base64.b64encode(font_path.read_bytes()).decode("ascii")

    st.markdown(
        f"""
        <style>
        @font-face {{
            font-family: '{font_name}';
            src: url('data:{mime_type};base64,{encoded_font}') format('{font_format}');
            font-weight: 100 900;
            font-style: normal;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def inject_webrtc_styles() -> None:
    font_path = Path.cwd() / "static" / "AdobeClean.otf"
    if not font_path.exists():
        return

    encoded_font = base64.b64encode(font_path.read_bytes()).decode("ascii")
    components.html(
        f"""
        <script>
        (function patchWebRTCStyles() {{
            function injectIntoIframe(iframe) {{
                try {{
                    const doc = iframe.contentDocument || iframe.contentWindow.document;
                    if (!doc || !doc.head || doc.head.querySelector('#webrtc-custom-styles')) return;
                    const style = doc.createElement('style');
                    style.id = 'webrtc-custom-styles';
                    style.textContent = `
                        @font-face {{
                            font-family: 'AdobeClean';
                            src: url('data:font/otf;base64,{encoded_font}') format('opentype');
                            font-weight: 100 900;
                            font-style: normal;
                        }}
                        .MuiButtonBase-root,
                        .MuiButton-root,
                        .MuiButton-contained,
                        .MuiButton-text {{
                            border-radius: 0 !important;
                            font-family: 'AdobeClean', sans-serif !important;
                            letter-spacing: 0.05em !important;
                        }}
                    `;
                    doc.head.appendChild(style);
                }} catch (error) {{
                    console.warn('[patcher] could not inject:', error);
                }}
            }}

            function findAndPatch() {{
                const iframes = window.parent.document.querySelectorAll('iframe');
                iframes.forEach(iframe => {{
                    if (iframe.src && iframe.src.includes('webrtc')) {{
                        if (iframe.contentDocument && iframe.contentDocument.readyState === 'complete') {{
                            injectIntoIframe(iframe);
                        }} else {{
                            iframe.addEventListener('load', () => injectIntoIframe(iframe));
                        }}
                    }}
                }});
            }}

            findAndPatch();
        }})();
        </script>
        """,
        height=0,
    )
