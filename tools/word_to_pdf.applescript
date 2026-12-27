-- preprint-style v0.1.0: export a Word document to PDF with Microsoft Word for Mac.
-- osascript tools/word_to_pdf.applescript /absolute/path/example.docx /absolute/path/example.pdf
-- Word may ask once for access to the folder; the document is closed without saving.
on run argv
  set inPath to item 1 of argv
  set outPath to item 2 of argv
  tell application "Microsoft Word"
    open file name inPath
    set doc to active document
    save as doc file name outPath file format format PDF
    close doc saving no
  end tell
end run
