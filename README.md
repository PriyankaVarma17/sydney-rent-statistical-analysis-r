# What Drives Rent in Sydney? Linear Regression and ANOVA (R)

A statistical report in **R** that measures how weekly rent in Sydney depends on **bedrooms, dwelling type and location**, using real NSW rental bond data, one-way and two-way ANOVA, post-hoc tests and multiple linear regression.

**Full report with code and charts: [rent_analysis.md](rent_analysis.md)** (R Markdown source: [rent_analysis.Rmd](rent_analysis.Rmd))

![Rent premium by region](images/coef-plot-1.png)

## Question
How much more do you pay for an extra bedroom, a house instead of a flat, or a better location, and are those differences statistically significant?

## Data
- **NSW Fair Trading rental bond lodgements** (NSW Government open data portal). Every new NSW tenancy lodges a bond with its weekly rent, dwelling type, bedrooms and postcode.
- Random sample of **30,000 new Greater Sydney tenancies that started in FY2015–16** (houses, flats/units, townhouses/terraces with 1–4 bedrooms), grouped into 18 regions by postcode
- `prepare_data.py` builds the sample from the raw open-data file

## Methods
- Descriptive statistics and visualisation (ggplot2)
- Log transformation of a right-skewed response
- **One-way ANOVA** (rent by dwelling type) with **Tukey HSD** post-hoc comparisons
- **Two-way ANOVA** with interaction (bedrooms × dwelling type)
- **Kruskal–Wallis** non-parametric robustness check
- **Multiple linear regression** on log(rent), with coefficients turned into % effects, residual diagnostics, and an 80/20 hold-out validation

## Key findings
- **Each extra bedroom adds about 27%** to weekly rent, holding location and dwelling type constant.
- **Location is the biggest driver:** the same property rents for about **113% more** in the City & Inner South, and about 105% more in the Eastern Suburbs, than in Blacktown & Blue Mountains.
- **Dwelling type matters much less than it looks:** townhouses and houses seem 6–12% dearer than flats in raw comparisons, but after controlling for bedrooms and region the difference shrinks to about ±2%.
- The model explains **about 55% of the variation in log rent** and predicts held-out rents with a **median error of about 13%**. The rest depends on things the bond data doesn't record (size, condition, parking, views).
- With 30,000 records every test is significant (p < 0.001), so the report focuses on **effect sizes**, not just p-values.

## How to run
```r
install.packages(c("readr", "dplyr", "ggplot2", "tibble", "rmarkdown"))
rmarkdown::render("rent_analysis.Rmd")
```

## Tools
R · dplyr · ggplot2 · base R stats (`aov`, `TukeyHSD`, `kruskal.test`, `lm`) · R Markdown · Python (data preparation)

## Author

**Priyanka Varma**, Data Scientist based in Sydney, Australia · [GitHub](https://github.com/PriyankaVarma17) · [LinkedIn](https://www.linkedin.com/in/priyanka-varma-177865290)
