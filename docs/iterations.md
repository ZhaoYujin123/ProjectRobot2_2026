# Iteration review

One student covers the product owner, scrum master and developer roles.
The three increments below summarize the demonstrations recorded on
16 December 2026. The repository was set up on 17 December 2026.
These dates distinguish the hardware work from the later Git imports.

| Increment | Question | Evidence from the demonstration | Decision |
| --- | --- | --- | --- |
| LED output | Can the matrix display three distinct digits? | The three frames in Task1_LED_Sequence.png show 1, 2 and 3. | Reuse the same three digits for the camera output. |
| Camera and matrix | Does the matrix agree with the camera? | Task2_Face_LED.png pairs camera IDs 0, 1 and 2 with digits 1, 2 and 3. | Keep the UART receiver unchanged when adding the hash log. |
| Hash logging | Can the displayed prefixes be checked against the saved data? | Task3_Face_Hashes.png and P5H001.TXT agree for all three IDs. Each row has a distinct 64-character digest. | Retain the log separately and document its limits. |

## Checks before presentation

- Show the assembled robot and both displays in the video.
- Explain why a capture can change even when the same person appears again.
- Use a fresh enrollment session if the camera has restarted.
- Check that the reviewer can open the repository and video links.

The saved demonstrations cover the three positive matches. They do not
measure accuracy across lighting conditions or estimate false matches.
