===========================================================
 PDF FORENSICS  -  Windows quick start
===========================================================

WHAT THIS IS
  A tool that checks a PDF for signs it was edited/modified
  and shows an easy-to-read result. It only DETECTS changes;
  it never hides or removes them.

-----------------------------------------------------------
 THE EASY WAY  -  the app window (recommended)
-----------------------------------------------------------
  1. Right-click the downloaded zip -> "Extract All..." ->
     choose a folder (e.g. Desktop) -> Extract.

  2. Double-click:   Start_PDF_Forensics.bat

     - The FIRST time, a small black window appears while it
       installs what it needs (needs internet, ~1 minute).
       If Python is missing it will tell you to install it
       from  https://www.python.org/downloads/  (tick
       "Add Python to PATH" during install), then run it again.

     - Then the APP WINDOW opens. No typing, no commands.

  3. In the window:
       * Click "Analyze a PDF..."   -> pick your PDF.
       * The verdict shows in colour (red = likely modified,
         green = no traces found) with the list of findings.
       * Click "Open full report" for the detailed web page.
       * "Compare two PDFs..." checks an original vs an edited
         copy and boxes the changed areas in red images (saved
         in the "reports" folder).

-----------------------------------------------------------
 ALTERNATIVE  -  drag and drop (no window)
-----------------------------------------------------------
  Drag a PDF file on top of  "Analyze_PDF.bat"  and let go.
  It prints the verdict and opens the report in your browser.

-----------------------------------------------------------
 IMPORTANT ABOUT RESULTS
-----------------------------------------------------------
  "NO TRACES FOUND" does NOT prove a file is original. Some
  edits leave no detectable trace. A positive result is
  evidence of editing; a clean result is not proof of
  authenticity.

-----------------------------------------------------------
 IF SOMETHING GOES WRONG
-----------------------------------------------------------
  Take a screenshot or copy the message and send it back in
  the chat - it will be fixed for you.
===========================================================
