What Drives Rent in Sydney? Linear Regression and ANOVA in R
================

- [Objective](#objective)
- [1. Load and explore](#1-load-and-explore)
- [2. One-way ANOVA: does rent differ by dwelling
  type?](#2-one-way-anova-does-rent-differ-by-dwelling-type)
- [3. Two-way ANOVA: bedrooms and dwelling type
  together](#3-two-way-anova-bedrooms-and-dwelling-type-together)
- [4. Robustness check:
  Kruskal–Wallis](#4-robustness-check-kruskalwallis)
- [5. Multiple linear regression](#5-multiple-linear-regression)
  - [Model diagnostics](#model-diagnostics)
- [6. Findings](#6-findings)
- [Limitations](#limitations)

## Objective

Use **statistical modelling** to measure how much weekly rent in Sydney
depends on **bedrooms, dwelling type and location**, and test whether
the differences between groups are statistically significant.

**Data:** NSW Fair Trading **rental bond lodgements** from the NSW
Government open data portal. Every new residential tenancy in NSW must
lodge a bond, recording the weekly rent, dwelling type, bedrooms and
postcode. I use a random sample of **30,000 new Greater Sydney tenancies
that started in FY2015–16** (see `prepare_data.py`).

**Methods:** descriptive statistics, one-way and two-way ANOVA, Tukey
post-hoc tests, a non-parametric check (Kruskal–Wallis), and multiple
linear regression on log rent with diagnostics.

## 1. Load and explore

``` r
library(readr)
library(dplyr)
library(ggplot2)
theme_set(theme_minimal(base_size = 12))

rent <- read_csv("data/sydney_new_bonds_fy2016_sample.csv", show_col_types = FALSE) %>%
  mutate(dwelling = factor(dwelling, levels = c("Flat/Unit", "Townhouse/Terrace", "House")),
         bedrooms_f = factor(bedrooms),
         region = factor(region))
glimpse(rent)
```

    ## Rows: 30,000
    ## Columns: 8
    ## $ month       <chr> "2015-07", "2015-07", "2015-07", "2015-07", "2015-07", "2015-07", "2015-07", "2015-07", ~
    ## $ region      <fct> Sutherland Shire, Liverpool, Canterbury-Bankstown, Lower North Shore, Eastern Suburbs, L~
    ## $ postcode    <dbl> 2230, 2170, 2194, 2066, 2036, 2060, 2089, 2113, 2017, 2074, 2229, 2756, 2166, 2159, 2034~
    ## $ suburb      <chr> "WOOLOOWARE", "CASULA", "CAMPSIE", "LANE COVE NORTH", "MATRAVILLE", "NORTH SYDNEY", "NEU~
    ## $ dwelling    <fct> Flat/Unit, House, Flat/Unit, Flat/Unit, House, Flat/Unit, Flat/Unit, Flat/Unit, Townhous~
    ## $ bedrooms    <dbl> 1, 4, 2, 1, 3, 1, 1, 1, 1, 1, 3, 1, 3, 4, 2, 1, 2, 4, 2, 3, 2, 2, 3, 2, 4, 2, 1, 2, 4, 1~
    ## $ weekly_rent <dbl> 390.00, 490.00, 450.00, 520.00, 650.00, 500.00, 410.00, 530.00, 550.00, 450.00, 700.00, ~
    ## $ bedrooms_f  <fct> 1, 4, 2, 1, 3, 1, 1, 1, 1, 1, 3, 1, 3, 4, 2, 1, 2, 4, 2, 3, 2, 2, 3, 2, 4, 2, 1, 2, 4, 1~

``` r
summary(rent$weekly_rent)
```

    ##    Min. 1st Qu.  Median    Mean 3rd Qu.    Max. 
    ##     100     430     525     577     650    3000

``` r
rent %>%
  group_by(dwelling, bedrooms) %>%
  summarise(n = n(), median_rent = median(weekly_rent), mean_rent = round(mean(weekly_rent)), .groups = "drop")
```

    ## # A tibble: 12 x 5
    ##    dwelling          bedrooms     n median_rent mean_rent
    ##    <fct>                <dbl> <int>       <dbl>     <dbl>
    ##  1 Flat/Unit                1  5522        480        485
    ##  2 Flat/Unit                2 11334        530        556
    ##  3 Flat/Unit                3  1874        688.       771
    ##  4 Flat/Unit                4    89        790        952
    ##  5 Townhouse/Terrace        1   204        500        484
    ##  6 Townhouse/Terrace        2  1129        580        583
    ##  7 Townhouse/Terrace        3  1501        580        652
    ##  8 Townhouse/Terrace        4   339        670        777
    ##  9 House                    1   134        300        354
    ## 10 House                    2   986        480        519
    ## 11 House                    3  4278        480        555
    ## 12 House                    4  2610        600        718

``` r
ggplot(rent, aes(weekly_rent)) +
  geom_histogram(bins = 60, fill = "steelblue") +
  scale_x_continuous(limits = c(0, 2000)) +
  labs(title = "Weekly rent is right-skewed", x = "Weekly rent ($)", y = "Tenancies")
```

![](images/distribution-1.png)<!-- -->

Rents are right-skewed, so the models use **log(rent)**. That makes the
residuals closer to normal and lets coefficients be read as **percentage
effects**.

``` r
ggplot(rent, aes(bedrooms_f, weekly_rent, fill = dwelling)) +
  geom_boxplot(outlier.alpha = 0.1) +
  coord_cartesian(ylim = c(0, 1500)) +
  labs(title = "Rent by bedrooms and dwelling type", x = "Bedrooms", y = "Weekly rent ($)", fill = NULL)
```

![](images/bedrooms-plot-1.png)<!-- -->

``` r
rent %>%
  group_by(region) %>%
  summarise(median_rent = median(weekly_rent), n = n()) %>%
  ggplot(aes(reorder(region, median_rent), median_rent)) +
  geom_col(fill = "darkorange") + coord_flip() +
  labs(title = "Median weekly rent by region (all dwellings)", x = NULL, y = "Median weekly rent ($)")
```

![](images/region-plot-1.png)<!-- -->

## 2. One-way ANOVA: does rent differ by dwelling type?

**H0:** mean log rent is the same for flats, townhouses and houses.
**H1:** at least one differs.

``` r
aov_dwelling <- aov(log(weekly_rent) ~ dwelling, data = rent)
summary(aov_dwelling)
```

    ##                Df Sum Sq Mean Sq F value Pr(>F)    
    ## dwelling        2     44  21.951   177.3 <2e-16 ***
    ## Residuals   29997   3714   0.124                   
    ## ---
    ## Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1

``` r
TukeyHSD(aov_dwelling)
```

    ##   Tukey multiple comparisons of means
    ##     95% family-wise confidence level
    ## 
    ## Fit: aov(formula = log(weekly_rent) ~ dwelling, data = rent)
    ## 
    ## $dwelling
    ##                                    diff         lwr         upr p adj
    ## Townhouse/Terrace-Flat/Unit  0.11468645  0.09885934  0.13051356     0
    ## House-Flat/Unit              0.05389800  0.04289456  0.06490143     0
    ## House-Townhouse/Terrace     -0.06078846 -0.07808845 -0.04348847     0

The raw comparison is misleading, though: houses usually have more
bedrooms *and* sit in cheaper outer suburbs. I need to control for those
factors.

## 3. Two-way ANOVA: bedrooms and dwelling type together

``` r
aov_two <- aov(log(weekly_rent) ~ bedrooms_f * dwelling, data = rent)
summary(aov_two)
```

    ##                        Df Sum Sq Mean Sq F value Pr(>F)    
    ## bedrooms_f              3    335  111.64 1026.09 <2e-16 ***
    ## dwelling                2    118   58.81  540.50 <2e-16 ***
    ## bedrooms_f:dwelling     6     43    7.15   65.74 <2e-16 ***
    ## Residuals           29988   3263    0.11                   
    ## ---
    ## Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1

``` r
rent %>%
  group_by(bedrooms_f, dwelling) %>%
  summarise(mean_log = mean(log(weekly_rent)), .groups = "drop") %>%
  ggplot(aes(bedrooms_f, exp(mean_log), colour = dwelling, group = dwelling)) +
  geom_line(linewidth = 1) + geom_point(size = 2) +
  labs(title = "Interaction plot: geometric mean rent", x = "Bedrooms", y = "Weekly rent ($)", colour = NULL)
```

![](images/interaction-plot-1.png)<!-- -->

## 4. Robustness check: Kruskal–Wallis

ANOVA assumes roughly normal residuals and equal variances.
Kruskal–Wallis is a rank-based test that doesn’t need those assumptions.

``` r
kruskal.test(weekly_rent ~ dwelling, data = rent)
```

    ## 
    ##  Kruskal-Wallis rank sum test
    ## 
    ## data:  weekly_rent by dwelling
    ## Kruskal-Wallis chi-squared = 317.1, df = 2, p-value < 2.2e-16

``` r
kruskal.test(weekly_rent ~ region, data = rent)
```

    ## 
    ##  Kruskal-Wallis rank sum test
    ## 
    ## data:  weekly_rent by region
    ## Kruskal-Wallis chi-squared = 9445.3, df = 17, p-value < 2.2e-16

## 5. Multiple linear regression

$$\log(\text{rent}) = \beta_0 + \beta_1 \cdot \text{bedrooms} + \text{dwelling type} + \text{region} + \text{month} + \varepsilon$$

``` r
rent <- rent %>% mutate(region = relevel(region, ref = "Blacktown & Blue Mountains"))
model <- lm(log(weekly_rent) ~ bedrooms + dwelling + region + month, data = rent)
s <- summary(model)
cat("R-squared:", round(s$r.squared, 3), " | Adjusted R-squared:", round(s$adj.r.squared, 3), "\n")
```

    ## R-squared: 0.552  | Adjusted R-squared: 0.551

``` r
coefs <- as.data.frame(s$coefficients) %>%
  tibble::rownames_to_column("term") %>%
  filter(!grepl("month|Intercept", term)) %>%
  transmute(term,
            estimate = round(Estimate, 3),
            pct_effect_on_rent = round(100 * (exp(Estimate) - 1), 1),
            p_value = signif(`Pr(>|t|)`, 3)) %>%
  arrange(desc(pct_effect_on_rent))
coefs
```

    ##                          term estimate pct_effect_on_rent   p_value
    ## 1    regionCity & Inner South    0.757              113.1  0.00e+00
    ## 2       regionEastern Suburbs    0.719              105.3  0.00e+00
    ## 3     regionLower North Shore    0.680               97.4  0.00e+00
    ## 4      regionNorthern Beaches    0.670               95.5  0.00e+00
    ## 5            regionInner West    0.613               84.7  0.00e+00
    ## 6     regionUpper North Shore    0.527               69.4  0.00e+00
    ## 7          regionRyde & Hills    0.395               48.4  0.00e+00
    ## 8      regionSutherland Shire    0.362               43.6  0.00e+00
    ## 9             regionSt George    0.358               43.1  0.00e+00
    ## 10             regionMid West    0.315               37.1  0.00e+00
    ## 11       regionHills District    0.307               35.9 4.55e-170
    ## 12           regionParramatta    0.295               34.3 2.92e-173
    ## 13                   bedrooms    0.238               26.9  0.00e+00
    ## 14 regionCanterbury-Bankstown    0.188               20.7  2.13e-95
    ## 15            regionLiverpool    0.073                7.5  1.14e-15
    ## 16  regionFairfield & Holroyd    0.070                7.2  2.52e-15
    ## 17  dwellingTownhouse/Terrace    0.022                2.2  7.08e-06
    ## 18            regionMacarthur    0.003                0.3  7.17e-01
    ## 19              regionPenrith   -0.011               -1.1  2.62e-01
    ## 20              dwellingHouse   -0.014               -1.4  1.24e-03

``` r
coefs %>%
  filter(grepl("region", term)) %>%
  mutate(term = sub("region", "", term)) %>%
  ggplot(aes(reorder(term, pct_effect_on_rent), pct_effect_on_rent)) +
  geom_col(fill = "seagreen") + coord_flip() +
  labs(title = "Rent premium by region vs Blacktown & Blue Mountains",
       subtitle = "Same bedrooms and dwelling type (regression estimate)",
       x = NULL, y = "% difference in weekly rent")
```

![](images/coef-plot-1.png)<!-- -->

### Model diagnostics

``` r
par(mfrow = c(2, 2))
plot(model, which = 1:4, pch = ".", col = rgb(0, 0, 1, 0.3))
```

![](images/diagnostics-1.png)<!-- -->

``` r
par(mfrow = c(1, 1))
```

``` r
set.seed(42)
idx <- sample(nrow(rent), 0.8 * nrow(rent))
fit <- lm(log(weekly_rent) ~ bedrooms + dwelling + region + month, data = rent[idx, ])
pred <- exp(predict(fit, rent[-idx, ]))
actual <- rent$weekly_rent[-idx]
cat("Hold-out R-squared (log scale):", round(cor(log(pred), log(actual))^2, 3), "\n")
```

    ## Hold-out R-squared (log scale): 0.561

``` r
cat("Median absolute % error:", round(100 * median(abs(pred - actual) / actual), 1), "%\n")
```

    ## Median absolute % error: 13 %

## 6. Findings

1.  **Bedrooms:** each extra bedroom adds about **26.9%** to weekly
    rent, holding location and dwelling type constant.
2.  **Dwelling type matters much less than it seems.** Before
    controlling for anything, townhouses rent for about 12% more than
    flats and houses about 6% more (one-way ANOVA). But once bedrooms
    and region are held constant, the effect almost disappears: a house
    is about **-1.4%** and a townhouse about **2.2%** different from a
    comparable flat. Tenants mainly pay for **bedrooms and location**,
    not dwelling type. The significant bedrooms × dwelling interaction
    shows the bedroom premium also varies by dwelling type.
3.  **Location is the biggest driver.** The most expensive region,
    **City & Inner South**, rents for about **113.1%** more than
    Blacktown & Blue Mountains for the same property.
4.  **Statistical significance:** ANOVA, Tukey and Kruskal–Wallis tests
    all find significant differences (p \< 0.001). With 30,000
    tenancies, though, even tiny effects are significant, which is why
    the **effect sizes** above matter more than the p-values.
5.  **Model fit:** bedrooms, dwelling type, region and month explain
    about **55%** of the variation in log rent (adjusted R² = 0.551).
    The rest reflects things the bond data doesn’t record, such as size,
    condition, parking and views.

## Limitations

- Data covers FY2015–16, so absolute rents are lower than today. The
  *relative* effects (bedrooms, dwelling type, location) are what matter
  for this analysis.
- Regions are approximate postcode groupings, not official boundaries.
- With 30,000 observations even small differences are “significant”, so
  I focus on **effect sizes** (% differences), not just p-values.
- Residual diagnostics show some heavy tails (luxury rentals). Robust
  regression or quantile regression would be natural next steps.
