# Google Flow for free: what it gives and how to use it well

Read on Google's help pages on 30 December 2026: [credits](https://support.google.com/flow/answer/16526234), [models](https://support.google.com/flow/answer/16352836). It changes often. The numbers the engine uses are in `kit/flow.json`. The price in Flow itself is always right.

| Without a subscription | |
|---|---|
| Free credits | 50 a day. Not kept for the next day |
| Veo 3.1 Lite | 10 credits for 4, 6 or 8 seconds at 720p. 5 clips a day |
| Omni Flash 1.2 | up to 10 seconds. 360p: 1 credit a second. 720p: 3 credits a second |
| Same people in every clip | Ingredients (pictures of your people). With Veo Lite only at 8 seconds |
| Not free | extending a clip, 11 to 15 seconds, upscaling |
| Busy hours | about 14:00 to 17:00 UTC a free account may not be able to make videos |
| Age and country | 18 or older, in a country where Flow works |

**"The 10 second limit is gone" is not true.** Long films are many short clips joined together. This engine does exactly that.

## Free days for a film (Veo Lite, no clip made twice)
| Film | All new clips | With pictures and reused refrains |
|---|---|---|
| 1 minute | 2 to 3 days | 1 day |
| 3 minutes | 5 to 7 days | 3 days |
| 10 minutes | 15 to 20 days | about 8 days |

A clip is slowed by up to a quarter where nobody speaks, so 8 seconds fill up to 9.4 seconds of a song.

## Which model for what
| You make | Take | Why |
|---|---|---|
| A music video, a film for the big screen | `veo-lite` | 720p for 10 credits |
| A drama for phones, people speak in many clips | `omni-draft` | 10 seconds for 10 credits, and a voice you can choose, shape and attach to a person. 360p is soft on a big screen |
| The two most important clips of a drama | `omni-720` | sharp and with the same voice |

**The same voice in every clip (Omni):** open the picture of the person, choose a ready voice, write how they speak (the `voice` of `film.json`), listen, save it to the person. Then attach that person in every clip where they speak.

**A frame of the shot before:** drag it from the `carry` folder into the prompt box, together with the pictures of the people.

## Make fewer clips twice
1. Pictures of people and places first. Do not start a clip before the user likes the faces.
2. Paste the whole prompt. Set results to 1, or every press costs double.
3. First clip of the film alone. Look at it. Then the rest of the day.
4. A bad clip: change one thing in the prompt, not five.

## Not done here
- **No second accounts and no borrowed accounts** to get more free credits. Google can close them, and the user's own Google account is worth more than ten clips. More speed: a paid plan, `omni-draft`, or fewer clips.
- No hidden robots. The user pastes and presses. Only when the user asks for it in this chat may the agent do it in the user's own open browser: say how many credits it costs, wait for a yes, one clip at a time, stop at a sign-in or a bot check.
- No removing of marks. Everything from Flow carries an invisible SynthID mark.

## Publishing
On YouTube, say "altered or synthetic content" when people or scenes look real. Use only songs, lyrics and faces the user may use.

## Clips from somewhere else
Any `.mp4` works: name it `clips/007.mp4`. With a graphics card of 8 GB or more, free models on the user's own ComfyUI make them without a daily limit (`/mash-tube-video-skill`, AI movie; about 18 GB to download, 5 seconds a clip, no sound). Without one, a free notebook service with graphics cards can run the same models some hours a week. The user makes that account, never you.
