===========================================================
 PDF FORENSICS  -  Windows quick start
===========================================================

WHAT THIS IS
  A tool that checks a PDF for signs it was edited/modified
  and writes an easy-to-read report. It only DETECTS changes;
  it never hides or removes them.

------------------------------------------------------------
STEP 1 - Unzip
------------------------------------------------------------
  Right-click the zip file you downloaded -> "Extract All..."
  -> pick a folder (e.g. your Desktop) -> Extract.
  You now have a folder called "pdf-forensics".

------------------------------------------------------------
STEP 2 - Make sure Python is installed (one time)
------------------------------------------------------------
  This tool needs Python (a free program).
  To check: you don't have to - just do Step 3. If Python is
  missing, the tool will pop up a message telling you to
  install it from:
        https://www.python.org/downloads/
  When installing, TICK the box "Add Python to PATH" on the
  first screen. Then come back to Step 3.

------------------------------------------------------------
STEP 3 - Analyze a PDF  (the easy way)
------------------------------------------------------------
  DRAG your PDF file on top of  "Analyze_PDF.bat"  and let go.

  OR double-click "Analyze_PDF.bat" and paste the PDF's path
  when it asks.

  The first time, it will spend a minute installing some
  libraries (needs internet). After that it's fast.

  When it finishes it:
    - prints the verdict in the black window
      (LIKELY MODIFIED / POSSIBLY MODIFIED / NO TRACES FOUND)
    - opens a full report in your web browser
    - saves the report in the "reports" folder

------------------------------------------------------------
STEP 4 - Compare two PDFs (optional)
------------------------------------------------------------
  Double-click "Compare_Two_PDFs.bat".
  Give it the ORIGINAL file and the EDITED file.
  It makes picture ("*_diff.png") images with the changed
  areas boxed in red, inside the "reports" folder.

------------------------------------------------------------
IMPORTANT NOTE ABOUT RESULTS
------------------------------------------------------------
  "NO TRACES FOUND" does NOT prove a file is original. Some
  edits leave no detectable trace. A positive result is
  evidence of editing; a clean result is not proof of
  authenticity.

------------------------------------------------------------
IF SOMETHING GOES WRONG
------------------------------------------------------------
  Copy whatever the black window says and send it back in
  the chat - it will be fixed for you.
===========================================================
