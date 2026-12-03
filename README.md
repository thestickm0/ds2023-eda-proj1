# Live dashboard

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/thestickm0/ds2023-eda-proj1/HEAD?urlpath=voila%2Frender%2Fdashboard.ipynb)

Dashboard link: https://mybinder.org/v2/gh/thestickm0/ds2023-eda-proj1/HEAD?urlpath=voila%2Frender%2Fdashboard.ipynb

The dashboard is `dashboard.ipynb`, served as a Voilà page. Binder installs the packages listed in `requirements.txt`.

This is a group project with multiple deliverables spread across the second half of the semester.

You will build an interactive dashboard exploring a dataset of your own choosing, then distill your main finding into a standalone infographic.

Your group may use any data for this project, as long as it is it meets these criteria:

It is tidy or can be converted into tidy form.
It has at least 3 grouping columns and 3 measurement columns.
It has at least 500 observations.
It is not a built-in dataset, such as one available in a package like Seaborn.
If you have questions about datasets, please ask the instructor.

Deliverables
There are multiple deliverables for this project, each with its own submission pages on Canvas.

Please review each deliverables page for instructions and the rubric.

1. Project Proposal
A short written proposal describing your dataset, your motivating research questions, and your planned approach.

2. Dashboard Mockups
Low-fidelity mockups of your planned dashboard, workshopped in class for peer and instructor feedback before implementation.

3. Final Presentations
Each group presents in a 10-minute slot during the last full week of class (after Thanksgiving week).

Two things are presented together in this slot:

Implemented dashboard. Your dashboard should contain at least two sections: an about section and an interactive section.
The about section provides an overview of the dataset and project goals, and highlights a few insights about the data through static visualizations. Think of this like a brief introductory article that catches the audience's attention and gives a sense of what the project is about and its key takeaways.
The interactive section contains at least three charts that meaningfully answer your research questions. Charts can be separate or connected from an interaction standpoint, but each should involve some interactivity, such as widgets (e.g., dropdowns, filters) in addition to micro-interactions (e.g., hovering, zooming). Think carefully about which charts benefit from interactivity and whether it brings real value for a given visualization.
Infographic (draft). A near-final draft of your infographic (see below), presented alongside the dashboard. Feedback from this presentation should inform your revisions before final submission.
Slides from your presentation should be included in your final submission.

4. Final Submission
Select the single main takeaway from your dashboard analysis and design a standalone infographic communicating it, combining text and chart(s) to tell that story clearly to someone who won't interact with the data themselves. You may use one chart or several, depending on what best supports the takeaway; the choice is yours.

This is the version of the infographic you present at final presentations, revised based on the feedback you received there.

Grading
Each deliverable has its own grading rubric, which will be provided separately closer to the relevant due date.


Submission Details
This is a group project.

# RESEARCH QUESTIONS (1 High → 2 Mid-level → Action + Target Each)
*Revised after proposal feedback. The dashboard follows these questions.*

**(1) How has the movie industry’s output and commercial performance changed over time?**

*Mid-level 1) How have the number of releases and the revenue per film changed by year?*

Action: Compute Derived Value, then Correlate

Target: count of films and mean/median `revenue_adj` per release year, compared against year

*Mid-level 2) Which years or decades had unusually high or low total box-office revenue?*

Action: Compute Derived Value (totals by year or decade), then Extremum

Target: total `revenue_adj` per year or decade, flagged where |z| > 1.5

**(2) How do a film’s characteristics, such as runtime, relate to its reach (TMDb popularity and revenue) and its reception (ratings)?**

*Mid-level 1) Do longer movies get less attention (TMDb popularity) or earn less (revenue)?*

Action: Correlate

Target: `runtime` against `popularity` and `revenue_adj` (Spearman correlation, with the median per runtime bracket)

*Mid-level 2) Do longer movies get higher scores?*

Action: Compute Derived Value (runtime brackets), then Characterize Distribution

Target: `vote_average` distribution per runtime bracket

**(3) How do genres differ in profitability and audience reception?**

*Mid-level 1) How are average ratings spread within each genre, and which genres vary most?*

Action: Characterize Distribution

Target: `vote_average`, grouped by genre (median, standard deviation)

*Mid-level 2) Which genres earn the most median profit, and has that ranking shifted across decades?*

Action: Compute Derived Value (median profit = `revenue_adj` − `budget_adj`), Filter (by decade), then Sort

Target: genre rank by median profit, per decade

**(4) Is critical success tied to commercial success?**

*Mid-level 1) Do highly rated movies make more money, and has that relationship changed by decade?*

Action: Correlate, then Filter (by decade)

Target: `vote_average` against log `revenue_adj`, with the correlation (r) per decade

*Mid-level 2) Which films break the pattern: hits nobody loved, or loved films nobody saw?*

Action: Find Anomalies

Target: films farthest from the trend between `vote_average` and `revenue_adj` (largest residuals)

# DATA NOTES

* **Missing budget and revenue are filtered out, not fixed.** Zero values, and values under $10K (almost always data-entry errors), are treated as missing and left out of the money charts. About 4,750 films report revenue, and about 3,800 report both budget and revenue, so profit covers those films only. This is a limitation of the analysis.
* **All money uses the inflation-adjusted columns** (`budget_adj`, `revenue_adj`, in 2010 dollars) that come with the dataset.
* **Popularity is a TMDb site metric**, based on activity on TMDb such as views and votes. It is not a count of viewers or tickets sold.
* **Revenue is box office only.** Home video, TV and streaming income is not counted, though it has been a large part of what films earn since the 1980s. *The Shawshank Redemption* is the classic case: it flopped in theaters in 1994 and found its audience on video and cable.
* **Coverage grows over time.** TMDb started in 2008 and is filled in by its users, so recent years are close to complete (about 700 films for 2014) while older years mostly list well-remembered films (32 for 1960). The rise in film counts is partly a coverage effect. In the 1960s only 5–14 films a year report revenue, so per-film figures for those years rest on a few hits (1965 is *The Sound of Music*, *Thunderball* and *Doctor Zhivago*).
* **Re-releases inflate older hits.** Lifetime grosses include later re-releases (*Star Wars* counts its 1997 Special Edition; *The Exorcist*, *E.T.*, *The Jungle Book* and *One Hundred and One Dalmatians* were also re-released), and the whole total is adjusted at the original year's inflation rate.
* **Ratings are given in hindsight.** TMDb votes were mostly cast after 2008, so older films that are still watched (often classics) rate higher: among films with 50+ votes, the 1960s average 6.95 and the 2000s 6.1. The runtime–rating pattern still holds for films released since 1990.
* **Worldwide markets and ticket prices changed.** Recent revenue includes international markets, such as China, that barely mattered to Hollywood in earlier decades, and 3D and IMAX surcharges after *Avatar* (2009) raised revenue per ticket. U.S. ticket sales peaked in 2002.
* **Incomplete years.** The 2010s cover only 2010–2015 (so decade totals undercount them), and 2015 lists fewer films than 2014 (629 vs 700).
* **Corrections and quirks.** *The Net* (1995) lists $1,106,279,658 in revenue, its $110,627,965 worldwide gross with an extra digit, so both loaders divide it by 10. Some revenue figures look U.S.-only rather than worldwide (*Whiplash* lists about $14M, close to its U.S. gross, against $40–50M worldwide). A few TV titles are included (TV movies, and the HBO series *The Jinx*), and some genre tags are loose (*Jackass Number Two* and *Selena* are tagged Documentary). Only 34 documentaries report profit, most released after 2000.

## Historical context for the charts

* **1965:** *The Sound of Music*, the peak of long "roadshow" epics. This is why 10% of 1960s films run 150+ minutes, and why 1965 tops the per-film revenue chart.
* **1967–68:** *Bonnie and Clyde* and *The Graduate* start "New Hollywood", and the MPAA rating system replaces the Hays Code.
* **1975–77:** *Jaws* and *Star Wars* begin the wide-release summer blockbuster. After this, revenue goes more and more to a few hits.
* **1980s:** home video becomes a major income source that box-office data misses.
* **1989–99:** Disney's animation revival, then *Toy Story* (1995), the first fully computer-animated feature. Animation rises to #1 by median profit in the 2000s.
* **2000s:** *The Lord of the Rings*, *Harry Potter* and superhero films (*Spider-Man* in 2002, Marvel from 2008) lift fantasy and science fiction. Low-budget horror (*Saw*, *Paranormal Activity*) brings horror back. Mid-budget dramas lose ground to franchise films.
* **2010s:** small films often get a token theater run next to a video-on-demand release, which is why many of the "loved but unseen" outliers report only $10–20K.
