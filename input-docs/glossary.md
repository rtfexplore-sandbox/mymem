# Glossary

My Memory's own terms, one line each. Use these words, with these meanings, in the Input Documents, the code and the tests. A PR that brings in a new term adds it here in the same PR. The software factory's own terms (PR Order, Input Document) are not listed here.

- **mym**: the My Memory command-line program.
- **Capture**: one piece of text the user saves, stored as one capture file.
- **Capture file**: the markdown file that holds one capture: front matter, then the text.
- **Capture folder**: the folder where capture files are written, set by `MYM_CAPTURE_DIR`.
- **Front matter**: the block between two `---` lines at the top of a markdown file that holds the file's properties.
- **captured**: the front matter property that holds the capture's local date and time.
- **Scenario**: one requirement written as an example that can be checked from outside, with an ID such as CAP-1.
