# Explain: wheels, sdists and immutable releases

`uv build` produced two files for the same release: `greetkit-0.1.0-py3-none-any.whl` and `greetkit-0.1.0.tar.gz`
(chapter sections 5 and 7). Write an explanation in your own words (about 10 to 15 sentences, in `answer.md`) that
answers these questions:

1. **Why do both files exist?** What is in each of them, and who needs which one? (Think of a person with an unusual
   platform, and of the tool that built the wheel in section 5.1.)
2. **Which one installs faster, and why?** Say what the installer does with each of the two files.
3. **A pure-Python package and a package with compiled code:** how does the wheel file name tell them apart, and
   why does the second kind need many wheels?
4. **Why can a version never be uploaded twice**, even after you delete the release? Give the reason that has to do
   with lock files and hashes.
5. **You uploaded `1.0.0` and found a typo in the README.** What do you do, and what do the words *yank* and *delete*
   change?

Answer from your understanding first, then compare with the model answer.
