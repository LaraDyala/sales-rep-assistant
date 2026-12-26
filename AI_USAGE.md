# How AI was used in this project

Tools: **Claude** (explanations, file skeletons, review, the portfolio redesign) and **GitHub Copilot** in VS Code (suggestions while typing).
No passwords, keys or personal data were sent to AI.

## Course project (the base of this version)

Claude proposed the structure of each file and code with gaps, and explained why each step was needed.
I filled the gaps, ran the code and checked the result.

| What AI did | How I checked it | Decision |
|---|---|---|
| Claude: skeleton of `prepare.py` with 10 gaps | ran it; first mixed up `utf-8` and `latin-1` and got `UnicodeDecodeError`, fixed it; the log shows 9994 → 9993 rows | ✅ accepted |
| Claude: 5 SQL queries with 8 gaps | ran each in `explore.py` and looked at the table | ✅ accepted |
| Editor suggestion in answer 3: "80% of customers are corporate" | the top-10 table has seven Consumer customers and one Corporate | ❌ rejected |
| Question 3 had only sales totals at first | I noticed that without the share of total revenue there is no conclusion; Claude added `share_pct` and `profit` | ✅ added |
| Claude: skeletons of `api.py` and `models.py` with 9 gaps | checked 201, 422, 404, 403 and 204 in `/docs` and compared with `app.log` | ✅ accepted |
| Claude: order number `COUNT(*) + 1` | after a delete the number could repeat | ✏️ Claude fixed it, a test was added |
| Claude: notebook for homework 9 with 15 gaps – model search on the same data | filled the gaps, wrote part of the conclusions myself; the features, threshold and the comparison with the rule come from there | ✅ accepted |
| Claude: `train_model.py` with 6 gaps | recall 95.7% for the model and 72.5% for the rule matched the notebook | ✅ accepted |
| Claude: route `POST /api/predict/loss` with 6 gaps | first wrote `raise 404()` and got `TypeError` (a number cannot be raised); then `HTTPException(503)`, but the `ModelMissing` class was unused and the error was not logged | ✏️ fixed to `raise ModelMissing()` |

## Portfolio version (this repository)

I asked Claude to build a portfolio version in a copy of the project, with three languages and a professional
interface. I am a UI/UX designer, so I set the direction and review the design decisions in [DESIGN.md](DESIGN.md).

| What AI did | How it was checked |
|---|---|
| English code and messages, EN/PL/UA translations (`ui/i18n.py`) | tests: every text exists in every language, the placeholders match, every key used in the code exists |
| New interface: top navigation, KPI tiles, Plotly charts, live discount check, tablet layout | every page renders in every language (Streamlit AppTest); screenshots on desktop, tablet portrait and landscape, light and dark |
| Colour palette and contrast | contrast ratios computed for every text/background pair (WCAG AA), chart colours checked with a colour-blindness validator |
| Built-in API mode for the online demo | the test suite runs the app with the API inside the Streamlit process |
| My requirement: reps read it on a tablet, mostly on the road | touch targets ≥ 44 px, stacked layout below 1000 px, a compact risk line under the slider in portrait |
