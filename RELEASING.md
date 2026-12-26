# Making a release

1. Update and test the owner's own copy of the app first.
2. Save that page's HTML to a file, and its `maps` folder too if a map changed.
3. Run:

       python3 tools/make_release.py OWNER_INDEX.html 1.4.1 "What changed, in one line" --forbid "names,that,must,not,appear"

   Add `--maps DIR` if a map changed.
4. If the app now does something new on the PC, add it to the list in `README.md`. The update task compares against that list.
5. Commit to `main` and push. Everyone's daily task picks it up within a day.
