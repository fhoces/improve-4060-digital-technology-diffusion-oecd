# Second calculation, written apart from the Python code: base R only, from the raw survey file to the coefficients.
# Rscript second.R <survey.csv> <deflators.csv> <country> <out.csv> [technology column, default ai]
a <- commandArgs(TRUE)
d <- read.csv(a[1], skip = 1); f <- read.csv(a[2], skip = 1); cc <- a[3]
tech <- if (length(a) > 4) a[5] else "ai"; d$ai <- d[[tech]]
unw <- cc %in% c("CAN", "DEU", "KOR"); noage <- cc %in% c("DEU", "EST", "GBR", "ITA")
i <- match(paste(d$year), paste(f$year))
d$y <- log(d$turnover / (f$deflator[i] * f$ppp[i]) / d$employment)
d <- d[!is.na(d$employment) & d$employment >= 10 & !is.na(d$turnover) & d$turnover > 0 & !is.na(d$sector2) & !is.na(d$ai), ]
d$wt <- if (unw) 1 else d$weight
d <- d[!is.na(d$wt) & d$wt > 0, ]
s <- ifelse(d$employment >= 250, "d", ifelse(d$employment >= 50, "c", ifelse(d$employment >= 20, "b", "a")))
g <- d$year - d$birth_year; g[!is.na(g) & g < 0] <- NA
ag <- ifelse(is.na(g), "z", ifelse(g >= 11, "c", ifelse(g >= 6, "b", "a")))
br <- c(1,5,10,13,16,19,20,21,22,24,26,27,28,29,31,35,36,41,45,49,55,58,61,62,64,68,69,72,73,77,84,85,86,87,90,94,97,99)
sec <- if (cc == "ISR" && tech == "ai") findInterval(d$sector2, br) else d$sector2
fm <- "y ~ ai + factor(s)"
if (!noage) fm <- paste(fm, "+ factor(ag)")
fm <- paste(fm, "+ factor(sec)"); if (length(unique(d$year)) > 1) fm <- paste(fm, "+ factor(year)")
m <- lm(as.formula(fm), data = d, weights = wt)
X <- model.matrix(m); e <- d$y - fitted(m); w <- d$wt; n <- nrow(X); k <- ncol(X)
B <- solve(crossprod(X * sqrt(w))); V <- B %*% crossprod(X * (w * e)) %*% B * n / (n - k)
lab <- c("ai", if (!noage) c("factor(ag)b", "factor(ag)c"), "factor(s)b", "factor(s)c", "factor(s)d")
nm <- c("AI", if (!noage) c("Age class: 6-10", "Age class: >10"), "Size class: 20-49", "Size class: 50-249", "Size class: 250+")
write.csv(data.frame(row = nm, coef = coef(m)[lab], se = sqrt(diag(V))[lab], n = n, r2 = summary(m)$r.squared), a[4], row.names = FALSE)
