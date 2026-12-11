# Rules for adding places to the food site (food/)

Places live in Firestore `places/<id>` (project food-recommendations-45bee) and are
mirrored in `food/places.json`. Write both whenever you add or change a place.

## Never write a description unless the owner gives one
- A new place gets `"description": ""` unless the owner says what it should say.
- Never fill it from Google Maps, reviews, Time Out, the screenshot's "Know before
  you go" notes, or your own summary of the place.
- When the owner does give a description, use their words (light grammar fixes only).
- The same goes for dish names, ratings and prices: don't invent them. If a rating
  isn't given, use 2 (🙂 Good) and say so in your reply.
- A dish the owner *wants to try* gets `"rating": 0` (🎯); it shows under "Want to try".

## Lists
- "!" = been / really like it (no `wantToGo`), "?" = `"wantToGo": true`,
  "🎲" = `"dice": true`. If the owner doesn't say, ask or say which you chose.

## Inbox ("✨ Add with AI")
- Read it with `scripts/read_inbox.py`; delete an item only after its places are added.
