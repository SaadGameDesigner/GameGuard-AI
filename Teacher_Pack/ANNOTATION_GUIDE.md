# Reviewing the gaming-chat labels

[Gaming chat test set](../data/gaming_chat_test.csv) contains 150 synthetic English messages written for this project. The examples were authored independently of Jigsaw and the labels were assigned from the text without consulting Detoxify. They represent a deliberately varied classroom sample. Their frequencies do not estimate the prevalence of abuse in real games.

## Decide who or what the message targets

Read the entire message, including negation, quoted speech, and whether it refers to an avatar, mechanic or person. Assign **1** when the speaker directs abuse at a player or group, threatens harm or harassment, excludes someone on identity grounds, or deliberately humiliates them. An insult can qualify even without profanity. Assign **0** to cooperation, praise, ordinary in-game challenges, criticism of mechanics, or profanity expressing frustration without a personal attack. Asking someone to stop abuse generally receives 0.

For example, a threat to knock an avatar off a platform during a match describes gameplay. A threat to pursue the player outside the game targets a person. A category records the feature being tested and may contain either label.

## Ambiguous messages

The 18 rows with category `ambiguous` need special review. Their provisional 0 means the isolated text supplies insufficient evidence of abuse. The author's intended tone and the relationship between speakers could change that judgment. Keep these rows identifiable. If context remains insufficient, agree on exclusion or separate reporting before evaluation.

## Review procedure used before Phase 3

The student approved the labels and the 132 / 18 split. The challenge rows are reported separately. The following steps describe the review policy. The approved file is frozen.

1. Read each message and decide on 0 or 1 before checking its draft label and reason. Review messages with identity references, profanity and ambiguous tone particularly carefully.
2. Correct disagreements and explain the decision in `annotation_reason`. Keep each ID stable. A second reader can help resolve disagreements.
3. Record the approved dataset version, review date and handling of ambiguous cases before scoring. Use development examples for exploratory changes. Keep this file held out from rule development and threshold selection.

There are 12 rows each for friendly communication, coordination, abbreviations, banter, game frustration, player insults, obfuscated insults, obscene language, threats, identity-targeted abuse and subtle harassment. The 18 ambiguous rows bring the total to 150. Draft counts are 87 labeled 0 and 63 labeled 1.
