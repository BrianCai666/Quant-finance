In the DMA-Dual-Moving-Average project, I identified several critical issues, including incorrect profit/loss calculations, unreliable data fetching, and extensive hardcoding, etc.. 

Since the original repository had become cluttered with legacy scripts, notes, and tangled branches, refactoring it directly proved too difficult. Therefore, I created a clean workspace to rewrite the project from scratch.


# Dual Moving Average Trading Strategy 
Copmpared to the DMA-Dual-Moving-Average project, this revised version has two crucial improvements. 

1. Stable data resources. Instead of taking account of complicated Internet settings and anti-scraper, akshare is more friednly to simple backtest.
2. Reasonable program structure. You can change the configs in src/config.py, or using terminal to input corresponding configs directly. 
