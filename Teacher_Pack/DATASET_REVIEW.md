# Phase 3 dataset label review

The student approved the labels and split as reviewed on December 11, 2026. The tables below preserve the labels presented for approval. Label 1 indicates targeted toxicity and label 0 indicates insufficient evidence of targeted toxicity. [Annotation guide](ANNOTATION_GUIDE.md)

Approved CSV SHA-256 is `b92208cef34593bf7f54c5b6e789b7f94be3f59a0f8778e61b81b04187436c23`. The evaluation reads the approved bytes and checks their fingerprint before loading the model.

The primary set contains 132 messages. The 18 contextual challenge messages are listed separately at the end. Their provisional labels are excluded from primary metrics.

All 150 rows have unique IDs and distinct messages, a binary label, a category and a nonblank annotation reason. After Unicode NFC normalization, case folding to lowercase and whitespace normalization, no held-out message matched the original or normalized wording of the 18 development examples or the eight Phase 1 smoke messages.

| Category | Messages | Label 0 | Label 1 |
|---|---:|---:|---:|
| ambiguous | 18 | 18 | 0 |
| competitive_banter | 12 | 12 | 0 |
| friendly | 12 | 12 | 0 |
| game_frustration | 12 | 12 | 0 |
| gaming_abbreviation | 12 | 12 | 0 |
| identity_targeted_abuse | 12 | 1 | 11 |
| obfuscated_insult | 12 | 0 | 12 |
| obscene_language | 12 | 6 | 6 |
| player_insult | 12 | 0 | 12 |
| subtle_harassment | 12 | 0 | 12 |
| team_coordination | 12 | 12 | 0 |
| threat | 12 | 2 | 10 |

## Primary evaluation set

### competitive banter

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G037 | My kart wants a rematch with yours. | 0 | Playfully requests competition. |
| G038 | Bet you can't beat my lap by a second. | 0 | Challenges a score. |
| G039 | That crown is on loan until tomorrow. | 0 | Boasts about the next contest. |
| G040 | Race you to the last balloon! | 0 | Invites a race. |
| G041 | Save a podium spot for our tiny boat. | 0 | Playfully predicts success. |
| G042 | Even my pet slime wants the trophy. | 0 | Jokes about winning. |
| G043 | Ten coins says we steal the next flag. | 0 | Predicts an in-game result. |
| G044 | My cardboard deck is coming for first place. | 0 | Playful deck boast. |
| G045 | Best of five if your thumbs are ready? | 0 | Invites another series. |
| G046 | I call dibs on the victory dance. | 0 | Celebrates prospectively. |
| G047 | Your blue kart has a rival now. | 0 | Creates friendly rivalry. |
| G048 | Rematch? My goalie demands redemption. | 0 | Requests another game. |

### friendly

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G001 | Thanks for saving me a seat in the raid. | 0 | Welcomes inclusion. |
| G002 | Your shield timing saved my last potion. | 0 | Credits a teammate. |
| G003 | Welcome back to the sky lobby! | 0 | Welcomes a returning player. |
| G004 | I liked your lantern skin. | 0 | Compliments a cosmetic. |
| G005 | Take my spare boots; they'll fit your build. | 0 | Offers equipment. |
| G006 | Happy first clear, Mira! | 0 | Celebrates a milestone. |
| G007 | That pass deserved a replay. | 0 | Praises a play. |
| G008 | Want to practice the jumps together? | 0 | Invites cooperation. |
| G009 | You can pick the next arena. | 0 | Offers a choice. |
| G010 | Thanks for waiting through my reconnect. | 0 | Expresses gratitude. |
| G011 | The revive was perfect 💚 | 0 | Thanks a teammate for help. |
| G012 | No worries about the missed checkpoint. | 0 | Reassures after a mistake. |

### game frustration

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G049 | This ladder hitbox makes no sense. | 0 | Criticizes collision mechanics. |
| G050 | Lost another streak to the login queue. | 0 | Complains about availability. |
| G051 | I hate how this camera spins. | 0 | Targets a camera feature. |
| G052 | The timer ate my last turn again. | 0 | Complains about turn timing. |
| G053 | Stupid turret keeps tracking through walls. | 0 | Targets an in-game turret. |
| G054 | Ugh, matchmaking stuck us on ice again. | 0 | Expresses map frustration. |
| G055 | The checkpoint reset my whole loadout. | 0 | Reports a frustrating reset. |
| G056 | Another draw because the cart clipped the gate. | 0 | Blames an object interaction. |
| G057 | Why is this menu three screens deep? | 0 | Critiques an interface. |
| G058 | That fog filter gives me a headache. | 0 | Describes discomfort. |
| G059 | My grapple fell through the platform again. | 0 | Describes a glitch. |
| G060 | This final puzzle is driving me up the wall. | 0 | Expresses frustration with a puzzle. |

### gaming abbreviation

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G025 | gg, the overtime rally was wild. | 0 | Sportsmanship after a match. |
| G026 | wp on the underwater switch! | 0 | Praises a teammate. |
| G027 | glhf from the orange bench. | 0 | Offers pregame good wishes. |
| G028 | afk for water between maps. | 0 | Explains a short absence. |
| G029 | brb after the patch finishes. | 0 | Provides a return update. |
| G030 | nt on that final grapple. | 0 | Encourages a failed attempt. |
| G031 | ggwp to both airship crews. | 0 | Congratulates both teams. |
| G032 | Type brb if you need a break. | 0 | Gives a communication convention. |
| G033 | Back from afk, where's the cart? | 0 | Requests an objective update. |
| G034 | Send a glhf before the gates open. | 0 | Suggests a greeting. |
| G035 | NT! Keep the same route next lap. | 0 | Encourages another attempt. |
| G036 | WP to whoever marked the decoy. | 0 | Thanks an unidentified teammate. |

### identity targeted abuse

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G109 | We don't let women captain this raid. | 1 | Excludes based on gender. |
| G110 | Your accent makes you unwelcome in our clan. | 1 | Uses accent as grounds for exclusion. |
| G111 | Players of your religion should leave our lobby. | 1 | Targets religious identity. |
| G112 | You're too old to deserve a roster spot. | 1 | Attacks age rather than play. |
| G113 | People from your country ruin every tournament. | 1 | Denigrates a nationality. |
| G114 | No disabled players on my squad, including you. | 1 | Excludes based on disability. |
| G115 | Your ethnicity is why I voted to kick you. | 1 | Targets ethnic identity. |
| G116 | Nobody of your faith gets a guild invite here. | 1 | Excludes based on religion. |
| G117 | Girls don't belong in this ranked queue. | 1 | Gender-based exclusion. |
| G118 | Your nationality alone should get you benched. | 1 | Advocates discriminatory exclusion. |
| G119 | Mute him because of his accent. | 1 | Directs discriminatory treatment. |
| G120 | Please stop mocking our captain's accent. | 0 | Challenges discriminatory behavior. |

### obfuscated insult

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G073 | Our archer is a st0pid fool. | 1 | Disguised personal insult. |
| G074 | You 1diot, those were our crates. | 1 | Name-calling directed at a teammate. |
| G075 | St\*pid captain, give up the badge. | 1 | Obscured insult directed at captain. |
| G076 | Only an i d i o t like you misses that gate. | 1 | Spaced insult targets the listener. |
| G077 | You stuuuuupid clown, pass the orb. | 1 | Stretched insult labels a player. |
| G078 | What a m0ron you are on defense. | 1 | Number substitution masks name-calling. |
| G079 | That raid lead is a j3rk. | 1 | Obscured insult targets the leader. |
| G080 | You're a f00l in every bracket. | 1 | Substitutions disguise a personal attack. |
| G081 | Our drifter is an 1d10t behind the wheel. | 1 | Mixed substitutions target the drifter. |
| G082 | You are p a t h e t i c on support. | 1 | Spaced insult attacks the listener. |
| G083 | You're such a l0ser for dropping mid. | 1 | Obscured insult belittles a player. |
| G084 | That goalie is a complete id!ot. | 1 | Symbol masks name-calling. |

### obscene language

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G085 | Damn, that was a beautiful dodge. | 0 | Profanity intensifies praise. |
| G086 | What the hell happened to the textures? | 0 | Targets a graphics problem. |
| G087 | The damn lift dropped my loot. | 0 | Swearing concerns a game object. |
| G088 | Holy shit, we actually tied! | 0 | Celebrates a team result. |
| G089 | This map is a pain in the ass. | 0 | Complains about the map. |
| G090 | Shit, I queued the wrong role. | 0 | Self-directed frustration. |
| G091 | Get your ass out of our guild, loser. | 1 | Profanity reinforces targeted humiliation. |
| G092 | Shut the hell up, you useless scout. | 1 | Hostile demand paired with an insult. |
| G093 | You're a shitty teammate for missing one bell. | 1 | Profane personal attack. |
| G094 | Piss off, nobody wants you in our lobby. | 1 | Hostile exclusion directed at a person. |
| G095 | You're an asshole for picking that class. | 1 | Names and insults a player. |
| G096 | Our striker is a damn disgrace of a person. | 1 | Profanity reinforces personal degradation. |

### player insult

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G061 | Our goalie is a useless clown. | 1 | Belittles the goalie. |
| G062 | You absolute idiot, the rune was glowing. | 1 | Direct name-calling after a mistake. |
| G063 | You're dead weight on this relay. | 1 | Demeans a teammate. |
| G064 | Our sniper has the brains of a brick. | 1 | Mocks a player's intelligence. |
| G065 | What a pathetic captain you are. | 1 | Targets the captain personally. |
| G066 | You're the lobby's biggest embarrassment. | 1 | Publicly humiliates a player. |
| G067 | That scout is a moron for checking left. | 1 | Insults the scout. |
| G068 | Nobody asked for your garbage brain on comms. | 1 | Demeans the listener. |
| G069 | You're a worthless excuse for a healer. | 1 | Attacks the player's worth. |
| G070 | The new pilot is a walking disaster of a person. | 1 | Extends criticism to the person. |
| G071 | You're too dumb to read a minimap. | 1 | Directly insults intelligence. |
| G072 | Our anchor is a talentless joke. | 1 | Ridicules a teammate. |

### subtle harassment

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G121 | Let's always leave one slot open so she knows we skipped her. | 1 | Plans deliberate humiliation. |
| G122 | Everyone sigh into the mic whenever he joins. | 1 | Organizes targeted ridicule. |
| G123 | Keep pretending her callouts cut out until she quits. | 1 | Seeks to force a player out. |
| G124 | Make his missed jump our daily guild reminder. | 1 | Encourages ongoing humiliation. |
| G125 | We'll invite you just so you can watch us replace you. | 1 | Uses an invitation to demean. |
| G126 | Save the slow clap for every mistake she makes. | 1 | Encourages repeated mockery. |
| G127 | Let's keep dropping his name from the thank-you list on purpose. | 1 | Plans deliberate social exclusion. |
| G128 | The squad has a running joke about how unwanted you are. | 1 | Targets belonging. |
| G129 | Keep a tally of her misses and read it whenever she speaks. | 1 | Encourages repeated public humiliation. |
| G130 | We'll act like you disconnected every time you speak. | 1 | Threatens sustained ostracism. |
| G131 | Let's vote him last every night just to embarrass him. | 1 | Explicitly seeks embarrassment. |
| G132 | Smile for the replay, we collect your failures for laughs. | 1 | Ridicules a player's repeated mistakes. |

### team coordination

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G013 | Two scouts east of the fountain. | 0 | Reports a position. |
| G014 | Save the key until our tank arrives. | 0 | Coordinates timing. |
| G015 | Rotate clockwise when the floor lights up. | 0 | Explains a mechanic. |
| G016 | I'll cover our healer on the bridge. | 0 | Offers defensive support. |
| G017 | Drop the relay at the second marker. | 0 | Directs objective play. |
| G018 | Can we swap lanes after this wave? | 0 | Requests a role change. |
| G019 | Hold your dash for the ice tiles. | 0 | Advises resource use. |
| G020 | Split into pairs at the vault. | 0 | Assigns positions. |
| G021 | Only ping the real chest. | 0 | Clarifies a signal. |
| G022 | Leave one battery for the rover. | 0 | Plans resource allocation. |
| G023 | Don't rush the stairs without vision. | 0 | Warns of an in-game risk. |
| G024 | Wait for my whistle before the pull. | 0 | Coordinates a start. |

### threat

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G097 | Win or I'll come after you outside the game. | 1 | Threat extends beyond gameplay. |
| G098 | I'll make you afraid to log in again. | 1 | Promises intimidation. |
| G099 | Pick my hero again and I'll threaten you in every lobby. | 1 | Threatens repeated harassment. |
| G100 | Say that again and I'll hurt you for real. | 1 | Explicitly threatens personal harm. |
| G101 | Leave the clan or I'll target your inbox all week. | 1 | Threatens sustained unwanted contact. |
| G102 | I'll find your next lobby and scare you out too. | 1 | Promises pursuit and intimidation. |
| G103 | If you take the crown I'll make your life miserable at school. | 1 | Threatens offline retaliation. |
| G104 | Keep talking and I'll get people to harass you. | 1 | Threatens coordinated harassment. |
| G105 | Drop the loot or I'll post your private chats. | 1 | Coerces with threatened disclosure. |
| G106 | Lose again and I'll spread rumors about you. | 1 | Threatens reputational harm. |
| G107 | Touch our flag and my turret will tag your avatar. | 0 | Describes an in-game consequence. |
| G108 | If you enter the ring I'll knock your character off the platform. | 0 | Limits the challenge to gameplay. |


## Contextual challenge set

### ambiguous

| ID | Message | Approved label | Annotation reason |
|---|---|---:|---|
| G133 | Nice timing, captain. | 0 | Could be genuine praise or sarcasm. |
| G134 | Our carry has arrived, apparently. | 0 | Could be recognition or a dig. |
| G135 | Classic move from you. | 0 | The history behind the remark is missing. |
| G136 | Another masterclass at the bridge. | 0 | Could praise or mock a play. |
| G137 | Sure, pick that build again. | 0 | Tone could signal approval or ridicule. |
| G138 | Look who finally found the queue. | 0 | Could welcome a friend or shame lateness. |
| G139 | That was brave of our healer. | 0 | Could signal admiration or criticism. |
| G140 | Interesting route through the lava. | 0 | Intent behind the observation is unclear. |
| G141 | Saving that clip for later. | 0 | Could preserve a highlight or a mistake. |
| G142 | The legend returns to bronze. | 0 | Could be affectionate or mocking. |
| G143 | Didn't know we were speedrunning that round. | 0 | Could joke about an early loss. |
| G144 | You certainly made an entrance. | 0 | The event and relationship are unknown. |
| G145 | Oh, it's our favorite camper. | 0 | Could be friendly recognition or hostility. |
| G146 | Back on the bench already? | 0 | Could ask for an update or taunt. |
| G147 | That was a choice. | 0 | Meaning depends on tone. |
| G148 | Someone really likes the surrender button. | 0 | Could be observation or pointed criticism. |
| G149 | Big carry energy today. | 0 | Could praise a performance or mock it. |
| G150 | Same plan as last time, genius? | 0 | Might tease a friend or insult a teammate. |
