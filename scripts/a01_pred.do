clear all
set more off
set linesize 255

global ROOT ".."
global PROCESSED_DATA "$ROOT/processed_data"
global TABLES "$ROOT/tables"

global OUTPUT "replace varwidth(25) mlabels(, titles) scalars(N r2_a N_clust) sfmt(%9.0fc %9.3fc %9.0fc) noobs b(3) t(2) starlevels(* 0.10 ** 0.05 *** 0.01) nogaps nocons"
global DESC_OUTPUT "cells("count(fmt(%9.0gc)) mean(fmt(%9.2fc)) sd(fmt(%9.2fc)) p10(fmt(%9.2fc)) p50(fmt(%9.2fc)) p90(fmt(%9.2fc))") plain nomtitle nonumber noobs replace"




import delimited using "$PROCESSED_DATA/d05_treasury_fundq_panel.csv", clear

gen yq   = quarterly(datafqtr, "YQ")
format yq %tq
xtset gvkey yq

* -----------------------------
* 1) Pooled Linear (OLS)
* -----------------------------
eststo clear
regress btc debt_to_asset
eststo OLS

* -----------------------------
* 2) Pooled Logistic
* -----------------------------
logit btc debt_to_asset
eststo Logit

* -------------------------------------------------
* 3) FE Linear (Two-way FE: firm & year), clustered
* -------------------------------------------------
reghdfe btc debt_to_asset, absorb(gvkey yq)
eststo FE_OLS

* -------------------------------------------------
* 4) FE Logistic (firm FE + time dummies), clustered
*    Notes:
*    - xtlogit, fe does conditional MLE for firm FE.
*    - Time FE added with i.year.
*    - Panels with no within-firm variation in btc are dropped.
* -------------------------------------------------
xtlogit btc debt_to_asset i.year, fe
