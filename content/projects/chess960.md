---
title: Fisher Information for Fischer Random
summary: How much of a chess result is decided before the first move? Newton's method, Fisher information and a collapsed Gibbs sampler on 1.2 million Lichess blitz games, comparing standard chess with Chess960.
topic: Statistics
thumb: /projects/chess960/thumb.png
blurb: Does opening theory change who wins at chess, and are all 960 Chess960 starting positions equally fair?
---

*Computational Statistics (NYU, Fall 2026), final project.*

**Abstract.** White always moves first, and that head start shows up in the results. Drawing on roughly 1.2 million rated blitz games from the Lichess open database (September 2025), this study asks how much of a result is settled before the first move, and whether removing opening theory changes the answer. White's score is modelled as a logistic function of the rating gap, with one parameter for White's edge at equal ratings ($\alpha$) and one for the predictive strength of rating ($\beta$). The model is fitted by Newton's method, and its error bars come from the Fisher information, confirmed by parametric and nonparametric bootstraps. Comparing standard chess with Chess960, a variant that shuffles the back rank and so makes memorized openings useless, reveals that White's edge is unchanged (about 51.6% at equal ratings; $p = 0.58$), as is the draw rate. Rating, however, predicts the outcome about 33% more strongly in Chess960 ($\hat\beta = 0.476$ versus $0.359$; $p = 6.1\times10^{-135}$). Within Chess960, the 960 starting positions show no detectable differences in fairness. The apparent spread between positions matches pure noise (Cochran's $Q$, $p = 0.745$), and a hierarchical normal model, fitted with a collapsed Gibbs sampler roughly 622 times more efficient than the textbook version, bounds the true spread at $\tau < 0.038$. Even at that bound, 95% of positions give White an expected score within about $\pm 1.9$ percentage points of the average.

## 1. Introduction

Every game of chess begins with a small imbalance: White moves first. That single tempo is small, yet over hundreds of thousands of games it leaves a clear mark on the results, which is why players care which color they draw. A second, less visible imbalance comes from preparation. Strong players spend years memorizing opening theory, and a rating may reward that memory as much as it rewards the ability to think over the board. Both effects are in place before a single piece moves. The question behind this project is how large they are, and whether taking opening theory away changes them.

Chess960, also known as Fischer Random, makes that question testable. Proposed by Bobby Fischer, the variant keeps every rule of chess but shuffles the pieces on the back rank, mirrored for both colors, which yields 960 possible starting positions. Memorized lines are of little use when the starting position changes from game to game. Because Lichess publishes every rated game in both variants, the two can be compared on the same site, under the same rating system and at the same time controls.

The analysis is organized around two questions, or *frames*.

**Frame 1: What is opening theory worth?** The same model is fitted to standard chess and to Chess960, and three quantities are compared: White's edge at equal ratings, the predictive strength of rating, and the draw rate. The two variants differ systematically only in the opening, so any gap between them speaks to what theory does.

**Frame 2: Are all 960 starting positions fair?** Some Chess960 positions might favor White more than others. Here, White's edge is estimated position by position, and a hierarchical model then measures how widely the true edges are spread.

**Related work.** Earlier analyses of Lichess Chess960 data reach opposite conclusions. Wiley (2022) identified a "best" position for White from raw win rates, without a significance test, whereas Molas (2023) compared positions pairwise with Bayesian tests on blitz games rated 1800--2100 and found that none stood out. Engines see real differences: Barthelemy (2025) evaluated all 960 positions with Stockfish, finding a mean advantage of about $+0.33$ pawns for White that varies from position to position, and Stump, Dorpalen-Barry, and Jain (n.d.) ran engine self-play across the full set. The link between White's score and the rating gap dates back to the Elo system (Elo 1978) and to Jeff Sonas's empirical work (Wikipedia contributors n.d.). Hierarchical Bayesian models have been applied to online chess by Gee et al. (2025), and Bayesian shrinkage to small samples of opening results by Lee (2021). This study adds three things: a rating-adjusted likelihood for each position, a direct estimate of the spread $\tau$ rather than a set of pairwise tests, and a single model applied to both variants.

**Methods.** The statistical toolkit comes from the course (Goodman 2026): maximum likelihood, Newton's method, Fisher information, the bootstrap (Efron 1979), likelihood-ratio tests (Wilks 1938), Gaussian hierarchical models and Markov chain Monte Carlo (MCMC). I implemented every estimator and sampler from scratch, then checked them against finite differences, simulated data with known parameters, SciPy's optimizer and an exact posterior.

Section 2 describes the data, and Section 3 sets out the model and methods. Results for the two frames appear in Sections 4 and 5, followed by a simulation check in Section 6. Section 7 interprets the findings and their limitations, and Section 8 concludes.

## 2. Data

The games come from the Lichess open database, released on Hugging Face under a CC0 license (Lichess 2025a, 2025b). Only the header columns were downloaded: ratings, result, time control, termination, event and starting position. Move text was not needed. Both variants are drawn from the same month, September 2025.

**Cleaning.** A game was kept if it was rated, finished normally or on time, and played between two players rated 1200 to 2200. Abandoned and unfinished games were discarded. To hold playing conditions fixed, the sample was then restricted to blitz using Lichess's own speed classes, which estimate a game's length as the base time plus 40 times the increment; blitz covers estimates from 180 to 479 seconds, or roughly 3 to 8 minutes. Each game is scored from White's side, 

$$y_i \in \{0, \tfrac12, 1\},$$

 for a loss, a draw or a win. In Chess960, the starting position is identified by White's back rank in the starting FEN, and all 960 positions occur in the data. A flag for tournament and Swiss events, taken from the event name, was also retained.

**Sample sizes.** Lichess recorded 341,652 Chess960 games in September 2025. Cleaning left 295,838, of which 166,043 were blitz; these form the analysis set. Standard chess is far more popular, and two of the month's roughly 62 files (the first and one from the middle) were enough. After the same cleaning, they supply 1,032,822 blitz games, so the standard-chess error bars are very small.

**A first look.** In the Chess960 sample, White wins 49.4% of games, 4.0% are drawn and Black wins 46.6%. White's average score is therefore $0.5137 \pm 0.0024$ (95% interval), about 11 standard errors above one half. That edge cannot be blamed on ratings: the mean rating gap is $+0.0$ points, with a standard deviation of 169 (Figure 10 in the appendix), so neither color tends to be the stronger player.

**Are positions assigned at random?** Frame 2 assumes that Lichess deals out positions at random. Under that assumption, the number of games per position follows a $\text{Binomial}(n, 1/960)$ distribution with $n = 166{,}043$, which has mean 173 and standard deviation 13.1. The observed counts range from 128 to 215, with a median of 173 and a standard deviation of 14.0 (Figure 1). The fit is close, though not perfect. A chi-square goodness-of-fit test picks up slightly more spread than chance allows ($\chi^2 = 1081.0$, $\mathrm{df} = 959$, $p = 0.004$; dispersion ratio 1.13), and the excess has a clear source. Tournament and Swiss games behave exactly as random assignment predicts (dispersion 1.02, $p = 0.36$, 46,363 games), but casual games do not (dispersion 1.18, $p = 10^{-4}$, 119,680 games). Rematches, in which the same two players replay a position, are the likely cause, although player names were not downloaded and the explanation could not be verified. Section 7.3 considers what this means for Frame 2.

![Figure 1](/projects/chess960/02_games_per_position.png)

*Figure 1. Number of blitz games for each of the 960 Chess960 starting positions, with the $\text{Binomial}(n, 1/960)$ distribution expected under random assignment (dashed). The counts are close to random, with slightly more spread than expected.*

## 3. Model and methods

### 3.1 A logistic model for White's score

Let $R_W$ and $R_B$ denote the two players' ratings, and let $x_i = (R_W - R_B)/100$ be the rating gap in hundreds of points. White's expected score is modelled as 
$$p_i = \sigma(\alpha + \beta x_i), \qquad \sigma(z) = \frac{1}{1 + e^{-z}}.
  \tag{1}$$

 Each parameter has a direct reading. Because $\alpha$ shifts the curve where the rating gap is zero, $\sigma(\alpha)$ is White's expected score between equally rated players, which is White's edge. The slope $\beta$ measures what each 100 rating points is worth; the larger it is, the better rating predicts the result.

The Elo system offers a useful benchmark. Its expected score, $E = 1/(1 + 10^{-\Delta R/400})$, can be rewritten as $\sigma\big(\tfrac{\ln 10}{4}\,x\big)$, which is model (1) with $\alpha_{\text{Elo}} = 0$ and $\beta_{\text{Elo}} = \ln 10/4 \approx 0.576$ (Elo 1978). In other words, Elo assumes that equal ratings produce exactly 50%. Since Lichess rates players with Glicko-2 (Glickman 2001) rather than Elo, the Elo curve serves only as a reference.

### 3.2 Maximum likelihood with Newton's method

The parameters $\theta = (\alpha, \beta)$ are estimated by maximum likelihood, treating each score as a Bernoulli outcome. (Draws enter as $y_i = \tfrac12$, a choice examined below.) The log-likelihood, gradient and Hessian are 

$$\begin{aligned}
  \ell(\theta) &= \sum_i \big[\, y_i \log p_i + (1 - y_i) \log(1 - p_i) \,\big], \\
  \nabla \ell(\theta) &= \sum_i (y_i - p_i) \begin{pmatrix} 1 \\ x_i \end{pmatrix}, \qquad
  H(\theta) = -\sum_i p_i (1 - p_i) \begin{pmatrix} 1 & x_i \\ x_i & x_i^2 \end{pmatrix}.
\end{aligned}$$

 Since $H$ is negative definite, $\ell$ is concave and has a unique maximum. No closed form exists, so the maximum is found numerically. Newton's method fits, at each guess, a parabola with the same slope and curvature as $\ell$, then jumps to its peak: 

$$\theta_{k+1} = \theta_k - H(\theta_k)^{-1} \nabla \ell(\theta_k).$$

 For this model the curvature $-H$ does not depend on the outcomes $y_i$, which makes it exactly the Fisher information, the quantity behind this project's title. Iteration starts from $\theta_0 = (0,0)$ and stops once the gradient reaches round-off level. To guard against coding errors, the gradient and Hessian were checked against finite differences, the solver was shown to recover known parameters from simulated data, and its answer was compared with SciPy's BFGS optimizer.

**Draws.** Scoring a draw as one half turns $\ell$ into a quasi-likelihood rather than a true likelihood. The estimates remain consistent, but the model-based error bars are no longer guaranteed. That concern is one reason for the nonparametric bootstrap described next: it resamples real games and is indifferent to how draws are scored.

### 3.3 Uncertainty: Fisher information and bootstraps

At the maximum, the inverse of the observed Fisher information $I(\hat\theta) = -H(\hat\theta)$ approximates the covariance of the estimates, $\mathrm{Cov}(\hat\theta) \approx I(\hat\theta)^{-1}$. From it follow standard errors, 95% confidence intervals and a joint 95% confidence ellipse for $(\alpha, \beta)$. This is a large-sample approximation, and draws complicate it further, so two bootstraps put it to the test (Efron 1979). The *parametric bootstrap* simulates fresh win/loss outcomes from the fitted model at the observed rating gaps and refits; the *nonparametric bootstrap* resamples the real games with replacement, draws included, and refits. Each is repeated 200 times. If the Fisher error bars are sound, roughly 95% of each bootstrap cloud should land inside the ellipse, and the bootstrap standard errors should match Fisher's to within their own Monte Carlo error, about 5% at 200 refits.

### 3.4 Comparing the two variants

Frame 1 relies on four nested models fitted to the pooled data: separate parameters for each variant (four parameters), one shared curve (two), a shared $\alpha$ with separate slopes (three), and a shared $\beta$ with separate intercepts (three). Each question then becomes a likelihood-ratio test of a full model against a restricted one, 

$$\Lambda = 2\,\big[\ell(\hat\theta_{\text{full}}) - \ell(\hat\theta_{\text{restricted}})\big] \approx \chi^2_{\mathrm{df}},$$

 where df is the number of parameters removed (Wilks 1938). Wald tests, reported alongside, agree. The two draw rates are compared with a two-sample $z$-test for proportions.

### 3.5 Per-position edges

For Frame 2, each starting position $p = 1, \dots, 960$ receives its own intercept, 
$$p_i = \sigma(\alpha_p + \hat\beta x_i),$$

 while the slope stays fixed at its overall estimate, $\hat\beta= 0.476$; its standard error of 0.004 is negligible at this scale. Each $\hat\alpha_p$ is estimated from that position's games alone, about 173 of them, by a one-dimensional Newton's method that handles all 960 positions at once. Its standard error, $s_p = 1/\sqrt{h_p}$, comes from the position's own Fisher information $h_p$. Whether the spread of the $\hat\alpha_p$ exceeds noise is judged from the standardized estimates 

$$z_p = \frac{\hat\alpha_p - \hat\alpha}{s_p},$$

 which should look standard normal if every position shares the same true edge. Two summaries follow: the number of positions with $|z_p| > 1.96$, and Cochran's $Q$ test (Cochran 1954), 

$$Q = \sum_{p} \frac{(\hat\alpha_p - \bar\alpha_w)^2}{s_p^2} \sim \chi^2_{959} \quad \text{if all positions are equal},$$

 where $\bar\alpha_w$ is the precision-weighted mean. The DerSimonian--Laird moment estimate of the spread is reported as well (DerSimonian and Laird 1986).

### 3.6 A hierarchical model for the spread between positions

A position with 173 games resembles a restaurant with three reviews. Even a perfect score is weak evidence, and a sensible diner assumes the truth lies closer to the typical rating. A hierarchical model formalizes that instinct. Each raw estimate is treated as a noisy measurement of the position's true edge, and the true edges as draws from a common bell curve: 

$$\hat\alpha_p \mid \alpha_p \sim \mathcal N(\alpha_p, s_p^2), \qquad \alpha_p \mid \mu, \tau \sim \mathcal N(\mu, \tau^2),
  \tag{2}$$

 with a flat prior on $\mu$ and a uniform prior on $\tau \ge 0$. The average edge is $\mu$; the true spread between positions is $\tau$. Frame 2 turns on $\tau$, since $\tau = 0$ would mean every position is equally fair.

Conditional on $\mu$ and $\tau$, each position's posterior blends its own estimate with the average, weighted by precision: 

$$\alpha_p \mid \mu, \tau, \text{data} \sim \mathcal N\!\Big( (1 - B_p)\,\hat\alpha_p + B_p\,\mu,\; (1 - B_p)\, s_p^2 \Big), \qquad
  B_p = \frac{s_p^2}{s_p^2 + \tau^2}.
  \tag{3}$$

 The shrinkage factor $B_p$ is the share of the total variance that is noise. If the real spread is small compared with the noise, $B_p$ approaches 1 and the estimate is pulled almost all the way to the average.

### 3.7 Sampling the posterior: textbook Gibbs and a collapsed sampler

**Textbook Gibbs.** The standard sampler cycles through three exact conditional draws:

- (a) each $\alpha_p$ from (3), given the current $\mu$ and $\tau$;

- (b) $\mu \mid \alpha, \tau \sim \mathcal N(\bar\alpha, \tau^2/P)$, where $\bar\alpha$ is the mean of the current $\alpha_p$ and $P = 960$;

- (c) $\tau^2 \mid \alpha, \mu = S/\chi^2_{P-1}$, where $S = \sum_p (\alpha_p - \mu)^2$ measures how spread out the current $\alpha_p$ are.

Although each step is exact, the steps are tightly coupled near $\tau = 0$. A small $\tau$ squeezes every $\alpha_p$ toward $\mu$ in step (a); the resulting $S$ in step (c) is small, and so is the next draw of $\tau$. The chain becomes trapped in the narrow neck of a funnel-shaped posterior, where it can move only in tiny steps. This behavior is a well-known weakness of hierarchical samplers (Neal 2003).

**Collapsed sampler.** The remedy is to integrate out $\mu$ and every $\alpha_p$ before drawing $\tau$ (Liu 1994). Under (2), the raw estimates are marginally $\hat\alpha_p \sim \mathcal N(\mu, s_p^2 + \tau^2)$. Integrating $\mu$ out under its flat prior, with weights $w_p = 1/(s_p^2 + \tau^2)$ and weighted mean $\hat\mu_\tau = \sum_p w_p \hat\alpha_p / \sum_p w_p$, leaves 

$$p(\tau \mid \text{data}) \;\propto\; \Big(\sum_p w_p\Big)^{-1/2} \prod_p w_p^{1/2}\,
  \exp\!\Big( -\tfrac12 \sum_p w_p (\hat\alpha_p - \hat\mu_\tau)^2 \Big), \qquad \tau \ge 0.
  \tag{4}$$

 This density has no standard form, so $\tau$ is updated by a Metropolis step: a random walk with step size 0.02, reflected at zero. Then $\mu \mid \tau \sim \mathcal N(\hat\mu_\tau, 1/\sum_p w_p)$ and each $\alpha_p$ from (3) are drawn exactly. Since $\tau$ now depends on the data directly and never on the squeezed $\alpha_p$, the trap disappears. Because $\tau$ is a single number, (4) can also be evaluated on a fine grid and normalized, giving an exact posterior against which both samplers can be checked.

**Diagnostics.** Each sampler was run as four chains, started at $\tau_0 = 0.001, 0.05, 0.1$ and $0.3$, for 50,000 iterations with 5,000 discarded as burn-in. Efficiency is measured by the effective sample size (ESS), computed from the chains' autocorrelation. Agreement between chains is measured by the Gelman--Rubin statistic $\hat R$, which compares between-chain and within-chain variance and should be close to 1 (Gelman and Rubin 1992).

### 3.8 A simulated all-equal world

The last check asks what the data would look like if every position were equally fair. Two hundred replicas of the September data were generated under that assumption. Each keeps the real games' positions and rating gaps but redraws every result as a win or loss from $\mathrm{Bernoulli}\big(\sigma(\hat\alpha+ \hat\beta x_i)\big)$, with one edge shared by all positions. The per-position fits are then rerun on each replica, recording the same three summaries as for the real data: the number of positions with $|z_p| > 1.96$, Cochran's $Q$ and the largest $|z_p|$. If the real data resemble these simulated worlds, luck alone explains the spread between positions.

## 4. Frame 1: What is opening theory worth?

### 4.1 The fit and its uncertainty

Starting from $(0, 0)$, Newton's method converges in six steps on the 166,043 Chess960 games (Figure 2). Progress is slow at first: the gradient norm falls from $4.6\times10^{4}$ to $6.6\times10^{3}$, 464 and 2.8. Then it collapses to $10^{-4}$ and $2.5\times10^{-12}$ in two steps, the quadratic convergence for which Newton's method is known, before levelling off at round-off. SciPy's BFGS optimizer lands within $4\times10^{-10}$ of the same answer. The estimates, with 95% Fisher intervals, are 

$$\hat\alpha= 0.0622 \;[0.0521,\, 0.0724], \qquad \hat\beta= 0.4760 \;[0.4683,\, 0.4836].$$

 At equal ratings, then, White scores $\sigma(\hat\alpha) = 51.6\%$, an edge about 12 standard errors above zero. The slope sits well below the Elo value of 0.576, meaning upsets are more common than the Elo formula predicts. Across rating gaps from $-400$ to $+400$, the fitted curve tracks the observed scores closely (Figure 2, right).

![Figure 2](/projects/chess960/03_newton_convergence.png)
![Figure 2](/projects/chess960/03_win_probability.png)

*Figure 2. Left: size of the gradient at each Newton iteration on the Chess960 data (log scale). The last two steps show quadratic convergence; the floor near $10^{-12}$ is round-off. Right: White's observed average score in 25-point bins of rating gap (dots, with 95% error bars), the fitted model (solid) and the Elo prediction (dashed).*

Both bootstraps support the Fisher error bars (Figure 3, Table 1). Because the rating gaps are centered at zero, the two estimates are nearly uncorrelated (correlation $+0.019$) and the ellipse stands upright. Of the parametric refits, 94% fall inside the Fisher 95% ellipse; of the nonparametric refits, 96.5%. The three sets of standard errors agree to within about 4%, inside the bootstrap's own noise at 200 refits. The agreement of the nonparametric bootstrap matters most, since it uses the real games and their draws: scoring a draw as one half evidently does not distort the error bars. The Fisher error bars are used for the rest of Frame 1.

![Figure 3](/projects/chess960/04_confidence_ellipse.png)

*Figure 3. Uncertainty in $(\hat\alpha, \hat\beta)$ for Chess960. Dashed: the 95% confidence ellipse from the Fisher information. Hollow circles: 200 parametric bootstrap refits. Filled dots: 200 nonparametric bootstrap refits.*

*Table 1. Standard errors of $\hat\alpha$ and $\hat\beta$ for Chess960 from three methods, and the share of bootstrap refits inside the Fisher 95% ellipse.*

| Method                  | SE$(\hat\alpha)$ | SE$(\hat\beta)$ | Inside 95% ellipse |
|:------------------------|:----------------:|:---------------:|:------------------:|
| Fisher information      |     0.00520      |     0.00391     |        ---         |
| Parametric bootstrap    |     0.00529      |     0.00403     |       94.0%        |
| Nonparametric bootstrap |     0.00506      |     0.00402     |       96.5%        |

### 4.2 Standard chess versus Chess960

Table 2 and Figure 4 set the same model, fitted to 1,032,822 standard blitz games, beside the Chess960 fit. Taken as a whole, the two curves differ decisively (likelihood-ratio $\Lambda = 612.1$, $\mathrm{df} = 2$, $p = 1.2\times10^{-133}$). The difference, though, lies entirely in one parameter.

*Table 2. Frame 1: the logistic model fitted to each variant (blitz, ratings 1200--2200, September 2025). Brackets are 95% Fisher intervals; the draw rate has a 95% interval.*

|                                     |         Chess960          |         Standard          |
|:------------------------------------|:-------------------------:|:-------------------------:|
| Games                               |          166,043          |         1,032,822         |
| $\hat\alpha$ (White's edge)         | 0.0622 \[0.0521, 0.0724\] | 0.0653 \[0.0614, 0.0692\] |
| White's score at equal ratings      |          51.56%           |          51.63%           |
| $\hat\beta$ (per 100 rating points) | 0.4760 \[0.4683, 0.4836\] | 0.3587 \[0.3533, 0.3642\] |
| White wins / draws / Black wins     |   49.4% / 4.03% / 46.6%   |   49.5% / 4.12% / 46.3%   |
| Draw rate, 95% interval             |     $\pm 0.09$ points     |     $\pm 0.04$ points     |

![Figure 4](/projects/chess960/05_alpha_beta_compare.png)

*Figure 4. Estimates of $\alpha$ (left) and $\beta$ (right) for each variant, with 95% Fisher intervals. The dashed lines mark no White edge ($\alpha = 0$) and the Elo slope ($\beta = 0.576$).*

**White's edge does not change.** The intercepts, 0.062 for Chess960 and 0.065 for standard chess, have almost completely overlapping intervals; the Chess960 interval is wider only because the sample is smaller. Translated into score, White makes 51.56% and 51.63% at equal ratings. A likelihood-ratio test of a shared $\alpha$ finds no evidence of a difference ($\Lambda = 0.31$, $\mathrm{df} = 1$, $p = 0.58$). Whatever the first move is worth, opening theory is not where that value comes from.

**Rating matters more without theory.** The slopes tell a different story. In Chess960, $\hat\beta= 0.476$; in standard chess, it is only 0.359. Rating is thus about 33% more predictive when theory is removed (ratio 1.33). The intervals lie far apart, and the likelihood-ratio test of a shared $\beta$ leaves no doubt ($\Lambda = 611.2$, $\mathrm{df} = 1$, $p = 6.1\times10^{-135}$; Wald $z = 24.4$). This was the least expected result of the study.

**Draws are just as rare.** At this level of blitz, only 4.03% of Chess960 games and 4.12% of standard games are drawn (Figure 5). The gap is not significant at the 5% level ($z \approx 1.8$, $p \approx 0.07$), and at 0.09 percentage points it would be negligible even if real. Win and loss shares are almost identical too.

![Figure 5](/projects/chess960/05_outcomes.png)

*Figure 5. Share of White wins, draws and Black wins in each variant. The draw rate is shown with its 95% interval.*

## 5. Frame 2: Are all 960 starting positions fair?

### 5.1 Raw per-position estimates

Fitted one at a time, the 960 per-position edges appear strikingly different, ranging from $-0.488$ to $0.509$ with a standard deviation of 0.160 (Figure 6, left). Read naively, that range would imply that some positions hand White a large advantage. Yet each estimate rests on only about 173 games. The typical standard error is 0.162, as large as the spread itself and roughly 31 times the overall standard error.

Once the noise is accounted for, the spread disappears. The standardized estimates $z_p$ follow a standard normal curve almost exactly, with a standard deviation of 0.985 (Figure 6, right). Fifty-three positions exceed $|z_p| = 1.96$, against about $48 \pm 7$ expected by chance. Cochran's test gives $Q = 929.8$ on 959 degrees of freedom ($p = 0.745$): if all 960 positions were equally fair, a spread at least this large would arise about 75% of the time. The DerSimonian--Laird estimate of the spread is exactly zero.

![Figure 6](/projects/chess960/06_raw_alpha_by_position.png)
![Figure 6](/projects/chess960/06_z_scores.png)

*Figure 6. Left: raw estimate $\hat\alpha_p$ for each of the 960 positions, sorted, with its 95% interval; the dashed line is the overall $\hat\alpha$. Right: histogram of the standardized estimates $z_p$, with the standard normal density expected if all positions are equal (dashed).*

### 5.2 Choosing a sampler

On these data, the textbook Gibbs sampler performs poorly (Figure 7, Table 3). Its chains linger near $\tau = 0$ for long stretches (Figure 11 in the appendix), and 45,000 post-burn-in draws per chain amount to only 18 effectively independent ones. With $\hat R = 1.014$, the four chains have not fully converged on a common answer. The collapsed sampler, by contrast, mixes almost at once. It achieves an ESS of 11,021 per chain, about 622 times the textbook figure, with $\hat R = 1.000$ and a Metropolis acceptance rate of about 73%. Its four chains also agree closely on the 95% upper bound for $\tau$ (0.0380 to 0.0384, compared with 0.0355 to 0.0385 for the textbook chains), and their running bounds settle on the exact value within the first few thousand draws (Figure 12 in the appendix). Every Frame 2 result that follows uses the collapsed sampler.

![Figure 7](/projects/chess960/08_mcmc_diagnostics.png)

*Figure 7. Textbook Gibbs versus the collapsed sampler. Left: a 2,000-iteration window of one chain of $\tau$ for each sampler. Right: autocorrelation of the $\tau$ chain against lag. The textbook chain stays correlated for thousands of iterations; the collapsed chain is nearly independent after one step.*

*Table 3. MCMC diagnostics for $\tau$: 4 chains per sampler, 50,000 iterations, 5,000 burn-in. The exact grid posterior gives a 95% upper bound of 0.0382.*

|                              |         Textbook Gibbs         |           Collapsed            |
|:-----------------------------|:------------------------------:|:------------------------------:|
| $\hat R$                     |             1.0141             |             1.0000             |
| ESS per chain                |               18               |             11,021             |
| 95% bound, per chain         | 0.0366, 0.0355, 0.0380, 0.0385 | 0.0384, 0.0380, 0.0380, 0.0380 |
| 95% bound, all chains pooled |             0.0373             |             0.0381             |

### 5.3 How big is the true spread?

The posterior for $\tau$ peaks at zero (Figure 8, left): the data favor no differences at all. The MCMC histogram matches the exact grid posterior, which further confirms that the sampler is correct. The posterior mean of $\tau$ is 0.0168 and the median is 0.0150, while the average edge, $\mu = 0.0620$, corresponds to a White score of 51.55%.

A posterior piled against zero calls for a different summary than an estimate with an error bar. The spread cannot be negative, yet the data cannot prove it is exactly zero, because a small difference could still hide in the noise. The informative question is how large $\tau$ could plausibly be, and the answer is its 95% upper bound. The exact calculation puts that bound at 0.0381--0.0382, the four pooled collapsed chains at 0.0381, and the single chain shown in the figure at 0.0386. The headline figure is therefore $\tau < 0.038$.

Expressed as a score, the bound is small. Even if $\tau$ sits at its upper limit, 95% of positions have a true edge within $\mu \pm 1.96\tau$, which translates into an expected score for White between 49.7% and 53.4%, or within about $\pm 1.9$ percentage points of 51.6%. No starting position is noticeably fairer or less fair than the rest.

![Figure 8](/projects/chess960/07_tau_posterior.png)
![Figure 8](/projects/chess960/07_shrinkage.png)

*Figure 8. Left: posterior of the true spread $\tau$ from the collapsed sampler (bars, one chain of 45,000 draws) and the exact grid calculation (dashed); the dotted line is the single chain's 95% upper bound. Right: shrinkage of each position's estimate from its raw value (left) to its posterior mean (right).*

### 5.4 Shrinkage of each position

The consequences for individual positions are shown in Figure 8 (right), where each line runs from a position's raw estimate to its posterior mean, the blend in (3). With per-position noise of $s_p \approx 0.16$ dwarfing any real difference, the mean shrinkage factor is $B_p = 0.991$. The standard deviation of the estimates falls from 0.160 to 0.0024, and every position ends up essentially at the average edge of 0.062. Positions that looked extreme in the raw data were, for the most part, simply lucky or unlucky.

## 6. Check: a simulated all-equal world

Table 4 and Figure 9 place the real data among 200 simulated Septembers in which every position is equally fair. On all three summaries, the real data fall comfortably within the simulated range. If anything, they are slightly less spread out than the simulations. Draws offer a likely explanation: a 4% draw rate makes real outcomes less variable than the simulated win/loss coin flips, so the Fisher standard errors err on the conservative side. The nonparametric bootstrap of Section 4 and the 0.985 standard deviation of the $z_p$ point the same way. By every measure used here, the real Chess960 data are indistinguishable from a world where all 960 positions are equally fair.

*Table 4. Real data versus 200 simulated all-equal worlds. The last column is the share of simulated worlds more extreme than the real data.*

| Summary                       | Real data | Simulated mean | More extreme |
|:------------------------------|:---------:|:--------------:|:------------:|
| Positions with $|z_p| > 1.96$ |    53     |      47.7      |    22.5%     |
| Cochran's $Q$                 |   929.8   |     957.5      |    71.5%     |
| Largest $|z_p|$               |   2.73    |      3.23      |    96.5%     |

![Figure 9](/projects/chess960/08_null_world.png)

*Figure 9. Distributions of three summaries over 200 simulated Septembers in which every position has the same edge (bars), with the real data (dashed): the number of positions with $|z_p| > 1.96$ (left), Cochran's $Q$ (middle) and the largest $|z_p|$ (right).*

## 7. Discussion

### 7.1 Why would rating matter more without theory?

The Frame 1 result invites an explanation. The one offered here is an interpretation, not something the data prove. In standard chess, a weaker player can lean on memorized lines and still reach a playable middlegame. Theory carries that player through the opening and conceals part of the skill gap, so rating predicts the result less well. Chess960 removes the crutch. With nothing to memorize, the difference in skill shows from the first move, and rating matters more.

Noisy ratings, at least, cannot account for the gap. Measurement error in the ratings flattens the fitted curve, a phenomenon known as attenuation. Chess960 players have played fewer rated games in their variant, so their ratings are the noisier ones; attenuation should therefore flatten the Chess960 curve, the opposite of what is observed. Other explanations remain open and are discussed among the limitations below. In both variants, $\hat\beta$ falls short of the Elo value of 0.576, as one would expect from a site that uses Glicko-2 and from fast games in which upsets are common.

### 7.2 Engines versus human games

At first sight, this study's null result for Frame 2 seems to clash with engine analyses, which do find differences between positions (Barthelemy 2025; Stump, Dorpalen-Barry, and Jain n.d.). The two are measuring different things. An engine evaluation estimates a position's value under near-perfect play, whereas these data record results between club players with 3 to 8 minutes on the clock. Whatever differences the engines detect, they are too small to surface in human blitz at this level, and the bound on $\tau$ quantifies how small: within about $\pm 1.9$ percentage points of score for 95% of positions. The finding agrees with Molas (2023), who also found that no position stands out, and extends it with a rating adjustment and an explicit bound on the size of any differences.

### 7.3 Limitations

**Selection.** Players who choose Chess960 may differ from those who stick to standard chess. Lichess also keeps separate rating pools for the two variants, so a 1600 in one is not necessarily a 1600 in the other. Frame 1 therefore compares two somewhat different populations, not merely two versions of the game. Following the same players across both variants would resolve this, but it requires player identities, which were not part of the download.

**Rematches.** Games within a position are not fully independent. In casual games, positions are repeated more often than random assignment predicts (dispersion 1.18), most likely because of rematches between the same two players. Treating such games as independent makes each position's standard error slightly too small, which biases the analysis toward finding differences between positions. Since none were found, the Frame 2 conclusion survives this bias.

**Draws as half a point.** Scoring a draw as one half turns the Bernoulli likelihood into a quasi-likelihood. The nonparametric bootstrap agrees with the Fisher error bars, so the approximation causes no visible harm here. An ordered logistic model with a separate draw outcome would be a natural extension.

**Approximations in Frame 2.** The hierarchical model treats each $\hat\alpha_p$ as normal with a known standard error, an approximation that leans on the central limit theorem with about 173 games per position. The slope was also held fixed when fitting per-position edges; its standard error of 0.004 is negligible next to per-position standard errors of about 0.16.

**Scope.** The results come from a single month, a single time control and a single rating window (blitz, 1200--2200), and the standard-chess sample covers only 2 of about 62 files. Whether they hold for classical chess or for elite players remains to be tested.

## 8. Conclusion

So how much of a chess result is decided before the first move? White's edge, about 51.6% at equal ratings, survives the removal of opening theory unchanged, and so does the draw rate. What changes is the weight of skill: rating predicts the result about a third more strongly in Chess960, consistent with the idea that memorized openings help weaker players keep pace. Among Lichess blitz players rated 1200 to 2200, no Chess960 starting position is detectably fairer than another. The spread between positions looks like luck (Cochran's $p = 0.745$), a simulated all-equal world reproduces the real data, and the hierarchical model caps the true spread at $\tau < 0.038$, so 95% of positions lie within about $\pm 1.9$ percentage points of the average score.

The project also illustrates two computational lessons from the course. Newton's method and the Fisher information deliver fast, accurate fits and error bars on a million games. And when parameters are tightly coupled, integrating some of them out can turn an MCMC sampler that barely moves into one roughly 622 times more efficient.

## Code and data availability

The code is written in Python 3.13 with NumPy, SciPy, pandas, Matplotlib and marimo. A single module, `src/chess960/model.py`, holds the log-likelihood, gradient, Hessian, Newton solver, Fisher covariance, bootstraps, per-position fits, Cochran's $Q$, both samplers, the exact grid posterior, and the autocorrelation, ESS and $\hat R$ diagnostics. Seventeen unit tests cover it, including finite-difference checks, parameter recovery on simulated data, and comparisons of both samplers with the exact posterior. Each analysis step has its own script; `scripts/runAll.py` regenerates every figure and exports every number in this report to `results/numbers.json`. The data are public (Lichess 2025a, 2025b).

## References

- Barthelemy, Marc. 2025. "Not All Chess960 Positions Are Equally Complex." <https://doi.org/10.48550/arXiv.2512.14319>.
- Cochran, William G. 1954. "The Combination of Estimates from Different Experiments." *Biometrics* 10 (1): 101--29.
- DerSimonian, Rebecca, and Nan Laird. 1986. "Meta-Analysis in Clinical Trials." *Controlled Clinical Trials* 7 (3): 177--88.
- Efron, Bradley. 1979. "Bootstrap Methods: Another Look at the Jackknife." *The Annals of Statistics* 7 (1): 1--26.
- Elo, Arpad E. 1978. *The Rating of Chessplayers, Past and Present*. New York: Arco.
- Gee, Adam, Sebastian O. Seese, James P. Curley, and Owen G. Ward. 2025. "Investigating Experiential Effects in Online Chess Using a Hierarchical Bayesian Analysis." *Journal of Quantitative Analysis in Sports*. <https://doi.org/10.1515/jqas-2025-0035>.
- Gelman, Andrew, and Donald B. Rubin. 1992. "Inference from Iterative Simulation Using Multiple Sequences." *Statistical Science* 7 (4): 457--72.
- Glickman, Mark E. 2001. "Dynamic Paired Comparison Models with Stochastic Variances." *Journal of Applied Statistics* 28 (6): 673--89.
- Goodman, Jonathan. 2026. "Computational Statistics, Fall 2026." Course notes, New York University. <https://math.nyu.edu/~goodman/teaching/ComputationalStatistics2026/ComputationalStatistics.html>.
- Lee, Jae-Hyun. 2021. "A Bayesian Approach on Chess Openings." Poster, UConn Sports Analytics Symposium. <https://statds.org/events/ucsas2021/posters/ucsas2021_09_Jae-Hyun_Lee.pdf>.
- Lichess. 2025a. "Chess960 Chess Games." Data set on Hugging Face (CC0), month used: September 2025. <https://huggingface.co/datasets/Lichess/chess960-chess-games>.
- ---------. 2025b. "Standard Chess Games." Data set on Hugging Face (CC0), month used: September 2025. <https://huggingface.co/datasets/Lichess/standard-chess-games>.
- Liu, Jun S. 1994. "The Collapsed Gibbs Sampler in Bayesian Computations with Applications to a Gene Regulation Problem." *Journal of the American Statistical Association* 89 (427): 958--66.
- Molas, Adam. 2023. "Analyzing Chess960 Data." Towards Data Science. <https://towardsdatascience.com/analyzing-chess960-data-da5c8cdb01de>.
- Neal, Radford M. 2003. "Slice Sampling." *The Annals of Statistics* 31 (3): 705--67.
- Stump, Christian, Galen Dorpalen-Barry, and Nikhil Jain. n.d. "Opening Analysis for Chess960." Computer software, GitHub. <https://github.com/stumpc5/chess960>.
- Wikipedia contributors. n.d. "First-Move Advantage in Chess." Wikipedia. <https://en.wikipedia.org/wiki/First-move_advantage_in_chess>.
- Wiley, R. 2022. "Using Lichess's Public Data to Find the Best Chess 960 Position." Lichess blog. <https://lichess.org/@/rdubwiley/blog/using-lichesss-public-data-to-find-the-best-chess-960-position/GCpB9WLH>.
- Wilks, Samuel S. 1938. "The Large-Sample Distribution of the Likelihood Ratio for Testing Composite Hypotheses." *The Annals of Mathematical Statistics* 9 (1): 60--62.

## Appendix: additional figures

![Figure 10](/projects/chess960/02_elo_diff.png)

*Figure 10. Distribution of the rating gap $R_W - R_B$ in the Chess960 blitz games. The mean is $+0.0$ and the standard deviation 169 points, so neither color is systematically stronger.*

![Figure 11](/projects/chess960/08_mcmc_textbook_gibbs.png)

*Figure 11. Full traces of $\tau$ for the four textbook Gibbs chains (burn-in shaded). The chains stay near zero or near 0.04 for long stretches.*

![Figure 12](/projects/chess960/08_running_bound.png)

*Figure 12. Running 95% upper bound on $\tau$ as more draws are used, for the four textbook Gibbs chains (left) and the four collapsed chains (right). The dashed line is the exact bound, 0.0382.*

## Presentation

The slides from the class presentation (16 December 2026): [Fisher Information for Fischer Random, slides (PDF)](/projects/chess960/presentation.pdf).
