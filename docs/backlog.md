# Product backlog

The robot should let a viewer check the recognition result without reading
the small camera screen. Each demonstration builds on the previous one.

| Order | User story | Acceptance check |
| --- | --- | --- |
| 1 | As an operator, I want to check the display before using the camera. | Start at 1. Press A three times to see 2, 3, 1. Press B from 2 or 3 to return to 1. |
| 2 | As an operator, I want to enroll one face at a time. | Enroll three faces in order. Repeated presses during one visit must not create duplicate IDs. |
| 3 | As a viewer, I want each recognized face to have its own digit. | Compare the camera and matrix side by side. Expect 0 to map to 1, 1 to 2 and 2 to 3. |
| 4 | As a viewer, I want the robot to clear a stale result. | Show an unknown face to get X. Remove all faces to clear the matrix. |
| 5 | As a reviewer, I want to verify the digest for a successful match. | Match three enrolled faces. Check the ID, digit and 64 hex characters in each row against the displayed prefix. Repeating a match must not add a duplicate row. |

## Scope

The goal is a classroom demonstration. Enrollment lasts one session.
Recognition scores are used for matching. The log supports inspection of
the demonstration and does not establish identity across sessions.
