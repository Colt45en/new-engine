Self-Evolving ML System figures

Files:

- `self_evolving_flow.tex` - TikZ/LaTeX source. Render with `pdflatex self_evolving_flow.tex` to produce a PDF, then convert to PNG using ImageMagick if desired:

  ```bash
  pdflatex self_evolving_flow.tex
  pdfcrop self_evolving_flow.pdf
  convert -density 300 self_evolving_flow-crop.pdf -quality 90 self_evolving_flow.png
  ```

- `self_evolving_flow.svg` - A small SVG flowchart rendered directly (included in the docs).
