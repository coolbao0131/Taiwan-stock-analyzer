#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台股分析工具 - 泰翔的持股監控
專注於簡單有效的趨勢判斷和籌碼分析
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import time
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from mplfinance import plot as mpfplot
import mplfinance as mpf
import warnings
warnings.filterwarnings('ignore')

# 設定中文字體
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

class TaiwanStockAnalyzer:
    def __init__(self):
        # 泰翔的持股清單 (股票代號: 名稱)
        self.portfolio = {
            '0056.TW': '元大高股息',
            '2330.TW': '台積電', 
            '2454.TW': '聯發科',
            '2412.TW': '中華電',
            '2317.TW': '鴻海',
            '1503.TW': '中興電',
            '3293.TW': '鈊象'
        }
    
    def get_stock_data(self, symbol, period='6mo'):
        """抓取股票資料"""
        try:
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            if len(data) == 0:
                print(f"⚠️  無法取得 {symbol} 的資料")
                return None
            return data
        except Exception as e:
            print(f"❌ 抓取 {symbol} 資料失敗: {e}")
            return None
    
    def analyze_trend(self, data, stock_name, symbol):
        """分析趨勢：結合日線和週線分析"""
        if data is None or len(data) < 20:
            return "資料不足"
        
        # 日線分析
        data['MA20'] = data['Close'].rolling(window=20).mean()
        data['MA5'] = data['Close'].rolling(window=5).mean()
        data['MA60'] = data['Close'].rolling(window=60).mean()
        
        # 週線資料 (取更長期間來確保週線資料充足)
        weekly_data = self.get_stock_data(symbol, period='2y')
        if weekly_data is not None and len(weekly_data) > 0:
            # 轉換為週線
            weekly = weekly_data.resample('W').agg({
                'Open': 'first',
                'High': 'max', 
                'Low': 'min',
                'Close': 'last',
                'Volume': 'sum'
            }).dropna()
            weekly['MA_W20'] = weekly['Close'].rolling(window=20).mean()
        else:
            weekly = None
        
        # 最近的價格資訊
        current_price = data['Close'].iloc[-1]
        ma20 = data['MA20'].iloc[-1]
        ma5 = data['MA5'].iloc[-1]
        ma60 = data['MA60'].iloc[-1] if len(data) >= 60 else None
        
        # 成交量分析 - 增加權重概念
        volume_ma10 = data['Volume'].rolling(window=10).mean().iloc[-1]
        volume_ma30 = data['Volume'].rolling(window=30).mean().iloc[-1]
        current_volume = data['Volume'].iloc[-1]
        
        # 計算成交量權重 (成交量越大，信號越可信)
        volume_weight = min(current_volume / volume_ma30, 3.0)  # 最高3倍權重
        
        # 近期高低點
        recent_high_20d = data['High'].iloc[-20:].max()
        recent_low_20d = data['Low'].iloc[-20:].min()
        
        # 趨勢判斷
        trend_score = 0
        signals = []
        
        # 1. 日線均線排列
        if current_price > ma20:
            if ma5 > ma20:
                trend_score += 2
                signals.append("✅ 日線多頭排列")
            else:
                trend_score += 1
                signals.append("✅ 站上20日線")
        elif current_price < ma20:
            if ma5 < ma20:
                trend_score -= 2
                signals.append("❌ 日線空頭排列")
            else:
                trend_score -= 1
                signals.append("❌ 跌破20日線")
        
        # 2. 週線趨勢判斷
        if weekly is not None and len(weekly) > 20:
            current_week_close = weekly['Close'].iloc[-1]
            weekly_ma20 = weekly['MA_W20'].iloc[-1]
            
            if not pd.isna(weekly_ma20):
                if current_week_close > weekly_ma20:
                    trend_score += 1.5
                    signals.append("🔥 週線趨勢向上")
                else:
                    trend_score -= 1.5
                    signals.append("❄️ 週線趨勢向下")
        
        # 3. 價格位置分析
        if current_price >= recent_high_20d * 0.98:
            trend_score += 1
            signals.append("🚀 接近20日新高")
        elif current_price <= recent_low_20d * 1.02:
            trend_score -= 1
            signals.append("📉 接近20日新低")
        
        # 4. 成交量分析 (加入權重概念)
        volume_signal = 0
        if current_volume > volume_ma10 * 1.5:
            volume_signal = 1
            signals.append(f"📊 成交量放大 (權重:{volume_weight:.1f}x)")
        elif current_volume < volume_ma10 * 0.5:
            volume_signal = -0.5
            signals.append(f"📊 成交量萎縮 (權重:{volume_weight:.1f}x)")
        
        # 根據成交量權重調整分數
        if volume_signal != 0:
            weighted_volume_score = volume_signal * volume_weight * 0.5
            trend_score += weighted_volume_score
        
        # 5. 長期趨勢 (60日均線)
        if ma60 is not None:
            if current_price > ma60:
                signals.append("📈 長期趨勢向上")
            else:
                signals.append("📈 長期趨勢向下")
        
        return {
            'price': current_price,
            'ma20': ma20,
            'ma5': ma5,
            'trend_score': trend_score,
            'signals': signals,
            'volume_weight': volume_weight,
            'current_volume': current_volume,
            'volume_ma': volume_ma10,
            'recommendation': self.get_recommendation(trend_score),
            'data': data  # 保留原始資料供畫圖用
        }
    
    def get_recommendation(self, trend_score):
        """根據趨勢分數給建議"""
        if trend_score >= 4:
            return "🚀 積極加碼"
        elif trend_score >= 2:
            return "💰 考慮加碼"
        elif trend_score >= 0.5:
            return "✋ 持有觀望"
        elif trend_score <= -4:
            return "⚡ 積極減碼"
        elif trend_score <= -2:
            return "🔴 考慮減碼"
        elif trend_score <= -0.5:
            return "⚠️  謹慎觀察"
        else:
            return "😐 中性持有"
    
    def plot_stock_chart(self, data, stock_name, symbol, save_path=None):
        """繪製K線圖"""
        if data is None or len(data) < 20:
            print(f"❌ {stock_name} 資料不足，無法繪製圖表")
            return None
            
        try:
            # 取最近60天的資料來畫圖
            plot_data = data.iloc[-60:].copy()
            
            # 設定移動平均線
            plot_data['MA5'] = plot_data['Close'].rolling(window=5).mean()
            plot_data['MA20'] = plot_data['Close'].rolling(window=20).mean()
            
            # 設定圖表樣式
            mc = mpf.make_marketcolors(
                up='r', down='g',           # 紅漲綠跌 (台股習慣)
                edge='inherit',
                wick={'up':'red', 'down':'green'},
                volume='in'
            )
            
            style = mpf.make_mpf_style(
                marketcolors=mc,
                gridstyle='-',
                y_on_right=True
            )
            
            # 準備附加圖表 (成交量)
            apds = [
                mpf.make_addplot(plot_data['MA5'], color='blue', width=1.5),
                mpf.make_addplot(plot_data['MA20'], color='orange', width=1.5)
            ]
            
            # 檔案名稱
            if save_path is None:
                filename = f"{stock_name}_{symbol.replace('.TW', '')}_chart.png"
            else:
                filename = save_path
                
            # 繪製圖表
            mpf.plot(
                plot_data,
                type='candle',
                style=style,
                addplot=apds,
                volume=True,
                title=f"{stock_name} ({symbol.replace('.TW', '')}) - 日K線圖",
                savefig=filename,
                figsize=(12, 8),
                tight_layout=True
            )
            
            print(f"📊 {stock_name} K線圖已儲存為：{filename}")
            return filename
            
        except Exception as e:
            print(f"❌ 繪製 {stock_name} 圖表失敗：{e}")
            return None
    
    def analyze_portfolio(self, draw_charts=True):
        """分析整個投資組合"""
        print("=" * 60)
        print("🏦 泰翔的持股健診報告 (升級版)")
        print(f"📅 分析時間：{datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("=" * 60)
        
        results = {}
        chart_files = []
        
        for symbol, name in self.portfolio.items():
            print(f"\n📈 {name} ({symbol.replace('.TW', '')})")
            print("-" * 40)
            
            data = self.get_stock_data(symbol)
            analysis = self.analyze_trend(data, name, symbol)
            
            if isinstance(analysis, dict):
                print(f"💲 目前價格：{analysis['price']:.2f}")
                print(f"📊 5日均線：{analysis['ma5']:.2f}")
                print(f"📊 20日均線：{analysis['ma20']:.2f}")
                print(f"📈 趨勢分數：{analysis['trend_score']:.1f}")
                print(f"🎯 建議：{analysis['recommendation']}")
                print(f"📊 當日成交量：{analysis['current_volume']:,.0f} (權重: {analysis['volume_weight']:.1f}x)")
                print("📋 技術信號：")
                for signal in analysis['signals']:
                    print(f"   {signal}")
                
                # 繪製K線圖
                if draw_charts and 'data' in analysis:
                    chart_file = self.plot_stock_chart(analysis['data'], name, symbol)
                    if chart_file:
                        chart_files.append(chart_file)
                
                results[name] = analysis
            else:
                print(f"❌ {analysis}")
                results[name] = None
            
            time.sleep(1)  # 避免API請求過快
        
        # 總結建議
        print("\n" + "=" * 60)
        print("📝 總結建議")
        print("=" * 60)
        
        buy_candidates = []
        sell_candidates = []
        strong_buy = []
        strong_sell = []
        
        for name, result in results.items():
            if result and isinstance(result, dict):
                rec = result['recommendation']
                if "積極加碼" in rec:
                    strong_buy.append(name)
                elif "考慮加碼" in rec:
                    buy_candidates.append(name)
                elif "積極減碼" in rec:
                    strong_sell.append(name)
                elif "考慮減碼" in rec:
                    sell_candidates.append(name)
        
        if strong_buy:
            print(f"🚀 積極加碼：{', '.join(strong_buy)}")
        if buy_candidates:
            print(f"🟢 可考慮加碼：{', '.join(buy_candidates)}")
        if strong_sell:
            print(f"⚡ 積極減碼：{', '.join(strong_sell)}")
        if sell_candidates:
            print(f"🔴 可考慮減碼：{', '.join(sell_candidates)}")
        if not any([strong_buy, buy_candidates, strong_sell, sell_candidates]):
            print("😌 目前持股狀況穩定，繼續持有觀望")
        
        if chart_files:
            print(f"\n📊 已產生 {len(chart_files)} 張K線圖")
        
        return results, chart_files

    def analyze_single_stock(self, symbol, draw_chart=True):
        """快速分析單一股票"""
        if symbol not in self.portfolio:
            print(f"❌ {symbol} 不在持股清單中")
            return None
            
        name = self.portfolio[symbol]
        print(f"🔍 快速分析：{name} ({symbol.replace('.TW', '')})")
        print("=" * 50)
        
        data = self.get_stock_data(symbol)
        analysis = self.analyze_trend(data, name, symbol)
        
        if isinstance(analysis, dict):
            print(f"💲 目前價格：{analysis['price']:.2f}")
            print(f"📊 5日均線：{analysis['ma5']:.2f}")
            print(f"📊 20日均線：{analysis['ma20']:.2f}")
            print(f"📈 趨勢分數：{analysis['trend_score']:.1f}")
            print(f"🎯 建議：{analysis['recommendation']}")
            print("📋 詳細信號：")
            for signal in analysis['signals']:
                print(f"   {signal}")
            
            if draw_chart and 'data' in analysis:
                chart_file = self.plot_stock_chart(analysis['data'], name, symbol)
                return analysis, chart_file
            
            return analysis, None
        else:
            print(f"❌ {analysis}")
            return None, None

def main():
    print("🤖 台股分析工具啟動中...")
    analyzer = TaiwanStockAnalyzer()
    
    # 完整分析
    print("開始完整投資組合分析...")
    results, chart_files = analyzer.analyze_portfolio(draw_charts=True)
    
    # 示範單一股票分析
    print(f"\n{'='*60}")
    print("💡 示範：單一股票快速分析")
    single_result, single_chart = analyzer.analyze_single_stock('2330.TW')

if __name__ == "__main__":
    main()