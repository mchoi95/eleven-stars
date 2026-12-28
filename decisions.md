# Decisions

Newest at the bottom. **[DEFAULT]** marks places where I took the obvious option.

## Agreed before building (you replied "go")
1. Look: handmade film set of wax, brass, velvet and painted wood.
2. Violence: eerie but tender. No blood.
3. Story told by short live voices. The mother is only heard through holes you shoot.
4. Movement: brisk walk and one quick dash. No jump, no crouch.
5. Losing: one difficulty that quietly helps; restart in the same room within seconds.
6. One fixed ending, performed by the player.
7. Public repository with a spoiler warning. **[DEFAULT]**
8. Free AI voices. **[DEFAULT]**
9. Credit name: mchoi95. **[DEFAULT]**
10. Oldest phone: about four years old, held sideways. **[DEFAULT]**
11. Poly Haven allowed for scanned surfaces; ambientCG allowed but not needed so far.

## While building
12. A beam comes back along the line you fired, not at the sun's angle. The shell is thick, so a hole only passes light along its own length. It also means light lands where enemies walk toward you.
13. Candlelight is baked in advance and looks expensive but costs phones almost nothing. Daylight is live.
14. Only verdigris iron can be holed. One colour, one rule, no tutorial text needed.
15. The outside uses real photographs of sky and meadow; nothing else in the game does. The contrast is the point.
16. Wax enemies are posed twelve times a second, like stop-motion. It looks deliberate, and hides that I can't hand-animate.
17. People are puppets with bead eyes and scarves over their mouths, so there is no lip-sync and no uncanny face.
18. One new idea per room for the bullet holes (see CLAUDE.md). A room without its own idea gets cut.
19. My own small file format and a custom renderer on three.js, instead of a full game engine. **[DEFAULT]** for web games of this size, and it keeps the download small.
20. The field of view is 62 degrees. Narrower than most shooters, so rooms feel like film sets and the big iron vaults feel heavy. **[DEFAULT]** for a cinematic look; can be widened in one place if someone feels queasy.
21. Lettering: Goudy Bookletter 1911 everywhere, because it looks like a printed theatre bill. **[DEFAULT]**
22. The opening has no fight for about a minute and a half. It teaches the goodnight signal (cover your lantern twice) that the ending depends on. The city's curfew then puts out thousands of windows and leaves only the stars.
23. The theatre fight begins on stage, not in the stalls: the audience is the enemy, so the player should be the show.
24. The ballroom is flooded so the floor works as a mirror, and the wall mirrors bounce beams. The dancers attack in waltz time.
25. Linnet's room has no fighting at all. A quiet room straight after the loudest one, and the first proof that outside is not on fire.
26. The lift to the top is the chandelier itself, winched up a shaft. It keeps the player in one place while the world moves, which is easier for people who rarely play.
27. The Chandler is a person holding up a sky, not a monster. He hangs from the city's great chandelier like a puppet. His crown candles are his health, so there is no health bar.
28. He fills in the stars you open, but never Linnet's. Hanne notices ("There's one he won't touch."). That is how the player learns he already knows.
29. He isn't killed. He lets go.
30. The ending outside happens in the evening, using a real photograph of a real sky. It is dim enough that lights below can be seen, and it answers "the sky is burning" honestly: it's a sunset.
31. One gesture carries the whole story: covering a light twice. Teo teaches it, the stars do it, the crowd outside does it, the player does it last.
32. The last picture is the same roof as the first, with one more star. The title changes to TWELVE STARS, and stays that way on the title screen after you finish.
33. Losing puts you back at the start of the same fight in about two seconds. Each loss makes the next try quietly easier (slower wind-ups, less damage, fewer extra enemies), and that wears off when you succeed.
34. A robot player walks and fights through every room so I can test the whole game without a human. It also walks and dashes from every reachable spot to look for gaps in the walls. It found two real ones (the wings of the stage, the ballroom door). Both are fixed.
35. If someone still manages to fall out of the world, the game puts them back where they last stood instead of killing them.
36. The title screen says "about half an hour". The robot takes about 17 minutes and never stops to look at anything. **PLACEHOLDER – VERIFY** with a real person.
37. No analytics, no accounts, no cookies. The saved place lives only in the player's own browser. **[DEFAULT]**
38. No open-source licence has been chosen for the game itself, so by default others may look but not reuse it. **[DEFAULT]**, yours to change.
39. Beams are fainter when you stand inside one or right next to it. Before this, the best place to stand was also the place where you couldn't see who was coming.
40. The title camera is tilted so that all eleven stars are always in view. One was cut off before, and the number is the point.
41. A small star shows while a room loads, so a slow connection doesn't look like a crash.
42. The trailer shows the first hole, the fights and the promise on the roof. It leaves out what the stars are, the picture in the upside-down room, the climb out and the ending. The voice through the hole is only ever "someone". **[DEFAULT]**
43. In the trailer each of the eleven letters in the title lights up on one note of the game's eleven-note theme.
44. The trailer is 81 seconds, 1600 by 900, and lives next to the game so it can be shared as a link too. **[DEFAULT]**
