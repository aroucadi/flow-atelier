#!/usr/bin/env python3
"""
build_cockpit_ui.py — Generates the high-craft Anti-Generic UI for Flow Atelier.
Synthesizes the Google Stitch 'Obsidian Command Atelier' design with full dynamic backend integration,
ergonomic responsive layout, 2-tier sidecar header, and compact stage navigation.
"""

import sys
from pathlib import Path

TARGET_FILES = [
    Path(r"D:\rouca\DVM\workPlace\flow-atelier\sidecars\flow-ui\web\index.html"),
    Path(r"C:\Users\rouca\.gemini\config\plugins\flow-atelier\sidecars\flow-ui\web\index.html"),
    Path(r"C:\Users\rouca\.gemini\antigravity\brain\6d6f8ace-ade0-49b9-aa72-d1574149dc59\cockpit_prototype.html"),
]

HTML_CONTENT = """<!DOCTYPE html>
<html class="dark" lang="en">
<head>
  <meta charset="utf-8"/>
  <meta content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" name="viewport"/>
  <meta content="web_standard" name="shell-type"/>
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"/>
  <meta http-equiv="Pragma" content="no-cache"/>
  <meta http-equiv="Expires" content="0"/>
  <title>Flow Atelier // Engineering Flow &amp; Delivery Studio</title>
  <link rel="preconnect" href="https://fonts.googleapis.com"/>
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin=""/>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,100..1000;1,9..40,100..1000&family=JetBrains+Mono:ital,wght@0,100..800;1,100..800&family=Newsreader:ital,opsz,wght@0,6..72,200..800;1,6..72,200..800&display=swap" rel="stylesheet"/>
  <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200" rel="stylesheet"/>
  <style>
    /* ==========================================================================
       OBSIDIAN COMMAND ATELIER — DESIGN SYSTEM TOKENS
       ========================================================================== */
    :root {
      --bg-void: #080b11;
      --bg-surface: #10131a;
      --bg-surface-low: #141720;
      --bg-surface-container: #1a1e27;
      --bg-surface-high: #242934;
      --bg-surface-highest: #2f3543;
      
      --outline-subtle: rgba(255, 255, 255, 0.08);
      --outline-mid: rgba(255, 255, 255, 0.14);
      --outline-focus: rgba(0, 242, 254, 0.5);

      --flow-cyan: #00f2fe;
      --flow-cyan-glow: rgba(0, 242, 254, 0.35);
      --flow-cyan-subtle: rgba(0, 242, 254, 0.12);
      
      --friction-amber: #fbb400;
      --friction-amber-glow: rgba(251, 180, 0, 0.35);
      --friction-amber-subtle: rgba(251, 180, 0, 0.12);

      --blocker-crimson: #ffb4ab;
      --blocker-crimson-bg: #93000a;
      --blocker-crimson-glow: rgba(255, 180, 171, 0.4);
      --blocker-crimson-subtle: rgba(255, 75, 95, 0.15);

      --text-primary: #e0e2eb;
      --text-muted: #849495;
      --text-dim: #546263;

      --font-display: 'Newsreader', Georgia, serif;
      --font-body: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      --font-mono: 'JetBrains Mono', Consolas, monospace;
    }

    *, *::before, *::after {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html, body {
      background-color: var(--bg-surface);
      color: var(--text-primary);
      font-family: var(--font-body);
      font-size: 13px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
      -moz-osx-font-smoothing: grayscale;
      min-height: 100vh;
      overflow-x: hidden;
      width: 100%;
    }

    /* Custom Scrollbar */
    ::-webkit-scrollbar {
      width: 5px;
      height: 5px;
    }
    ::-webkit-scrollbar-track {
      background: var(--bg-void);
    }
    ::-webkit-scrollbar-thumb {
      background: var(--bg-surface-high);
      border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
      background: var(--outline-mid);
    }

    /* ==========================================================================
       RESPONSIVE 2-TIER COMMAND HEADER
       ========================================================================== */
    header.command-header {
      position: sticky;
      top: 0;
      z-index: 100;
      background: rgba(11, 14, 20, 0.94);
      backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--outline-subtle);
      display: flex;
      flex-direction: column;
      width: 100%;
      box-sizing: border-box;
    }

    /* Top Row: Brand + Status + Quick Action Icons */
    .header-top-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 8px 16px;
      height: 46px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
      gap: 8px;
    }

    .brand-cluster {
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
      flex-shrink: 1;
    }
    .status-beacon-pulse {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--flow-cyan);
      box-shadow: 0 0 10px var(--flow-cyan-glow);
      animation: beacon-pulse 2.2s infinite ease-in-out;
      flex-shrink: 0;
    }
    @keyframes beacon-pulse {
      0%, 100% { opacity: 0.8; transform: scale(1); }
      50% { opacity: 1; transform: scale(1.25); box-shadow: 0 0 16px var(--flow-cyan); }
    }

    .brand-title {
      font-family: var(--font-display);
      font-size: 16px;
      font-weight: 500;
      letter-spacing: 0.03em;
      text-transform: uppercase;
      color: var(--text-primary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .context-badge {
      font-family: var(--font-mono);
      font-size: 10px;
      letter-spacing: 0.04em;
      color: var(--text-muted);
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      padding: 2px 7px;
      border-radius: 10px;
      white-space: nowrap;
      flex-shrink: 0;
    }

    /* Header Actions: Compact icon pills */
    .header-actions {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-shrink: 0;
    }
    .action-chip-btn {
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      color: var(--text-primary);
      font-family: var(--font-mono);
      font-size: 11px;
      padding: 4px 10px;
      border-radius: 12px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.2s ease;
      white-space: nowrap;
    }
    .action-chip-btn:hover {
      border-color: var(--flow-cyan);
      box-shadow: 0 0 8px var(--flow-cyan-subtle);
      color: var(--flow-cyan);
    }
    .action-chip-btn.btn-scan {
      background: var(--flow-cyan-subtle);
      border-color: rgba(0, 242, 254, 0.4);
      color: var(--flow-cyan);
    }
    .action-chip-btn.btn-scan:hover {
      background: var(--flow-cyan);
      color: #00282b;
      font-weight: 600;
    }
    .action-chip-btn.btn-recycle {
      border-color: rgba(255, 180, 171, 0.3);
      color: var(--blocker-crimson);
    }
    .action-chip-btn.btn-recycle:hover {
      background: var(--blocker-crimson-subtle);
      border-color: var(--blocker-crimson);
    }

    /* Bottom Row: Full-Width Segmented Tab Navigation */
    .header-nav-row {
      display: flex;
      align-items: center;
      padding: 6px 12px 7px;
      background: rgba(8, 11, 17, 0.5);
    }
    nav.command-nav {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      width: 100%;
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 8px;
      padding: 2px;
      gap: 2px;
    }
    .nav-tab-btn {
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-family: var(--font-body);
      font-size: 11px;
      font-weight: 500;
      padding: 6px 8px;
      border-radius: 6px;
      cursor: pointer;
      transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      white-space: nowrap;
      text-overflow: ellipsis;
      overflow: hidden;
    }
    .nav-tab-btn:hover {
      color: var(--text-primary);
      background: rgba(255, 255, 255, 0.04);
    }
    .nav-tab-btn.active {
      background: var(--flow-cyan);
      color: #00282b;
      font-weight: 600;
      box-shadow: 0 0 10px rgba(0, 242, 254, 0.35);
    }

    /* Quick Squad Bar with Smooth Horizontal Scroll */
    .squad-pill-bar {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 8px 16px;
      background: var(--bg-void);
      border-bottom: 1px solid var(--outline-subtle);
      overflow-x: auto;
      scroll-behavior: smooth;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: thin;
    }
    .squad-pill-btn {
      background: var(--bg-surface-container);
      border: 1px solid var(--outline-subtle);
      color: var(--text-primary);
      font-family: var(--font-mono);
      font-size: 11px;
      padding: 4px 10px;
      border-radius: 12px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      white-space: nowrap;
      transition: all 0.2s ease;
      flex-shrink: 0;
    }
    .squad-pill-btn:hover {
      border-color: var(--outline-mid);
      transform: translateY(-1px);
    }
    .squad-pill-btn.active {
      background: rgba(0, 242, 254, 0.15);
      border-color: var(--flow-cyan);
      color: var(--flow-cyan);
      box-shadow: 0 0 10px var(--flow-cyan-subtle);
      font-weight: 600;
    }
    .pill-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      flex-shrink: 0;
    }
    .dot-cyan { background: var(--flow-cyan); box-shadow: 0 0 6px var(--flow-cyan); }
    .dot-amber { background: var(--friction-amber); box-shadow: 0 0 6px var(--friction-amber); }
    .dot-crimson { background: var(--blocker-crimson); box-shadow: 0 0 6px var(--blocker-crimson); }

    /* Narrow-Mode Stage Jump Navigation */
    .stage-jump-bar {
      display: none;
      grid-template-columns: repeat(3, 1fr);
      gap: 4px;
      padding: 6px 16px;
      background: rgba(16, 19, 26, 0.95);
      border-bottom: 1px solid var(--outline-subtle);
    }
    @media (max-width: 1200px) {
      .stage-jump-bar {
        display: grid;
      }
    }
    .stage-jump-btn {
      background: var(--bg-surface-high);
      border: 1px solid var(--outline-subtle);
      color: var(--text-muted);
      font-family: var(--font-mono);
      font-size: 10px;
      padding: 5px 8px;
      border-radius: 6px;
      cursor: pointer;
      text-align: center;
      transition: all 0.2s ease;
      white-space: nowrap;
    }
    .stage-jump-btn:hover {
      color: var(--text-primary);
      border-color: var(--outline-mid);
    }
    .stage-jump-btn.active {
      background: var(--flow-cyan-subtle);
      border-color: var(--flow-cyan);
      color: var(--flow-cyan);
      font-weight: 600;
    }

    /* ==========================================================================
       EMPTY STATE HERO
       ========================================================================== */
    .empty-state-container {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: calc(100vh - 120px);
      padding: 36px 20px;
      text-align: center;
      background: radial-gradient(circle at 50% 40%, rgba(0, 242, 254, 0.06), transparent 60%);
      box-sizing: border-box;
      width: 100%;
    }
    .empty-orb-scanner {
      position: relative;
      width: 120px;
      height: 120px;
      margin-bottom: 20px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .orb-ring {
      position: absolute;
      border-radius: 50%;
      border: 1px dashed var(--outline-mid);
    }
    .orb-ring-1 { width: 110px; height: 110px; border-color: rgba(0, 242, 254, 0.2); animation: spin-slow 24s linear infinite; }
    .orb-ring-2 { width: 75px; height: 75px; border-color: rgba(251, 180, 0, 0.25); animation: spin-reverse 18s linear infinite; }
    .orb-ring-3 { width: 44px; height: 44px; border-color: rgba(0, 242, 254, 0.4); }
    .orb-center-beacon {
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: var(--flow-cyan);
      box-shadow: 0 0 16px var(--flow-cyan);
      animation: beacon-pulse 1.8s infinite ease-in-out;
    }
    @keyframes spin-slow { 100% { transform: rotate(360deg); } }
    @keyframes spin-reverse { 100% { transform: rotate(-360deg); } }

    .empty-title {
      font-family: var(--font-display);
      font-size: 24px;
      font-weight: 400;
      margin-bottom: 8px;
      letter-spacing: -0.01em;
      color: var(--text-primary);
    }
    .empty-subtext {
      max-width: 460px;
      font-size: 13px;
      color: var(--text-muted);
      line-height: 1.6;
      margin-bottom: 24px;
      padding: 0 8px;
    }
    .empty-action-group {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
      justify-content: center;
      width: 100%;
      max-width: 460px;
    }
    @media (max-width: 600px) {
      .empty-action-group {
        flex-direction: column;
      }
      .btn-hero-primary, .btn-hero-secondary {
        width: 100%;
        justify-content: center;
      }
    }
    .btn-hero-primary {
      background: var(--flow-cyan);
      color: #00282b;
      font-family: var(--font-body);
      font-weight: 600;
      font-size: 12px;
      padding: 10px 18px;
      border-radius: 18px;
      border: none;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      box-shadow: 0 0 16px var(--flow-cyan-glow);
      transition: all 0.2s ease;
    }
    .btn-hero-primary:hover {
      box-shadow: 0 0 24px rgba(0, 242, 254, 0.6);
      transform: translateY(-1px);
    }
    .btn-hero-secondary {
      background: var(--bg-surface-high);
      color: var(--text-primary);
      font-family: var(--font-body);
      font-weight: 500;
      font-size: 12px;
      padding: 10px 18px;
      border-radius: 18px;
      border: 1px solid var(--outline-mid);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s ease;
    }
    .btn-hero-secondary:hover {
      border-color: var(--flow-cyan);
      color: var(--flow-cyan);
    }

    /* ==========================================================================
       3-STAGE COMMAND ATELIER LAYOUT
       ========================================================================== */
    .command-deck-grid {
      display: grid;
      grid-template-columns: 30% 38% 32%;
      min-height: calc(100vh - 100px);
      background: var(--bg-void);
      width: 100%;
      box-sizing: border-box;
    }
    @media (max-width: 1200px) {
      .command-deck-grid {
        grid-template-columns: 1fr;
      }
    }

    /* STAGE 1: Flow Telemetry Stream */
    .stage-telemetry {
      padding: 20px 16px;
      border-right: 1px solid var(--outline-subtle);
      border-bottom: 1px solid var(--outline-subtle);
      background: rgba(16, 19, 26, 0.6);
      display: flex;
      flex-direction: column;
      gap: 14px;
      box-sizing: border-box;
    }
    .stage-header {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--outline-subtle);
    }
    .stage-num-tag {
      font-family: var(--font-mono);
      font-size: 10px;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      text-transform: uppercase;
      margin-bottom: 2px;
    }
    .stage-headline {
      font-family: var(--font-display);
      font-size: 20px;
      font-weight: 500;
      color: var(--text-primary);
    }

    .telemetry-card {
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 8px;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      transition: border-color 0.2s ease;
    }
    .telemetry-card:hover {
      border-color: var(--outline-mid);
    }
    .telemetry-label-row {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
    }
    .telemetry-title-group {
      display: flex;
      align-items: center;
      gap: 7px;
      font-weight: 500;
      font-size: 12px;
    }
    .telemetry-val-badge {
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 600;
    }
    .val-cyan { color: var(--flow-cyan); }
    .val-amber { color: var(--friction-amber); }
    .val-crimson { color: var(--blocker-crimson); }

    /* Segmented Progress Track */
    .metric-track-bar {
      width: 100%;
      height: 6px;
      background: var(--bg-surface-high);
      border-radius: 3px;
      overflow: hidden;
      position: relative;
    }
    .metric-fill-bar {
      height: 100%;
      border-radius: 3px;
      transition: width 0.6s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .fill-cyan {
      background: var(--flow-cyan);
      box-shadow: 0 0 10px var(--flow-cyan-glow);
    }
    .fill-amber {
      background: var(--friction-amber);
      box-shadow: 0 0 10px var(--friction-amber-glow);
    }
    .fill-crimson {
      background: var(--blocker-crimson);
      box-shadow: 0 0 10px var(--blocker-crimson-glow);
    }

    /* 7-Slot WIP Timeline Gauge */
    .wip-slot-gauge {
      display: grid;
      grid-template-columns: repeat(7, 1fr);
      gap: 3px;
      height: 6px;
    }
    .wip-slot {
      background: var(--bg-surface-high);
      border-radius: 2px;
      transition: background 0.3s ease;
    }
    .wip-slot.active-cyan { background: var(--flow-cyan); box-shadow: 0 0 6px var(--flow-cyan-glow); }
    .wip-slot.active-amber { background: var(--friction-amber); box-shadow: 0 0 6px var(--friction-amber-glow); }
    .wip-slot.active-crimson { background: var(--blocker-crimson); box-shadow: 0 0 6px var(--blocker-crimson-glow); }

    .telemetry-meta-row {
      display: flex;
      justify-content: space-between;
      font-family: var(--font-mono);
      font-size: 10px;
      color: var(--text-muted);
      letter-spacing: 0.04em;
    }

    /* Real-Time Blocker Callouts */
    .blocker-callout-panel {
      margin-top: 6px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .blocker-item-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 7px 10px;
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 6px;
      cursor: pointer;
      transition: all 0.2s ease;
      gap: 8px;
    }
    .blocker-item-row:hover {
      border-color: rgba(255, 180, 171, 0.4);
      background: var(--blocker-crimson-subtle);
    }
    .blocker-name-text {
      display: flex;
      align-items: center;
      gap: 7px;
      font-size: 12px;
      color: var(--text-primary);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      min-width: 0;
    }
    .badge-severity-p0 {
      font-family: var(--font-mono);
      font-size: 10px;
      font-weight: 600;
      color: var(--blocker-crimson);
      background: rgba(255, 75, 95, 0.15);
      border: 1px solid rgba(255, 75, 95, 0.3);
      padding: 1px 5px;
      border-radius: 4px;
      flex-shrink: 0;
    }
    .badge-severity-p1 {
      font-family: var(--font-mono);
      font-size: 10px;
      font-weight: 600;
      color: var(--friction-amber);
      background: rgba(251, 180, 0, 0.15);
      border: 1px solid rgba(251, 180, 0, 0.3);
      padding: 1px 5px;
      border-radius: 4px;
      flex-shrink: 0;
    }

    /* STAGE 2: Systemic Topology Constellation */
    .stage-constellation {
      padding: 20px 16px;
      border-right: 1px solid var(--outline-subtle);
      border-bottom: 1px solid var(--outline-subtle);
      background: var(--bg-void);
      position: relative;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      overflow: hidden;
      box-sizing: border-box;
    }
    .constellation-glow-backdrop {
      position: absolute;
      inset: 0;
      pointer-events: none;
      background: radial-gradient(circle at 50% 48%, rgba(0, 242, 254, 0.08), transparent 65%);
    }
    .constellation-svg-wrapper {
      position: relative;
      z-index: 10;
      flex: 1;
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 300px;
      padding: 8px 0;
    }
    svg.constellation-svg {
      width: 100%;
      max-width: 440px;
      height: auto;
      overflow: visible;
    }
    .node-group {
      cursor: pointer;
      transition: transform 0.2s ease;
    }
    .node-group:hover {
      transform: scale(1.04);
    }

    /* Selected Vector Readout Bar */
    .vector-readout-card {
      position: relative;
      z-index: 10;
      padding: 14px;
      border-radius: 8px;
      background: rgba(20, 23, 32, 0.85);
      backdrop-filter: blur(12px);
      border: 1px solid var(--outline-subtle);
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin-top: 10px;
    }
    .vector-header-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    .vector-squad-title {
      display: flex;
      align-items: center;
      gap: 7px;
      font-size: 13px;
      font-weight: 600;
      min-width: 0;
    }
    .status-tag-pill {
      font-family: var(--font-mono);
      font-size: 10px;
      letter-spacing: 0.04em;
      padding: 2px 7px;
      border-radius: 8px;
      white-space: nowrap;
      flex-shrink: 0;
    }
    .tag-cyan { background: var(--flow-cyan-subtle); color: var(--flow-cyan); border: 1px solid rgba(0, 242, 254, 0.3); }
    .tag-amber { background: var(--friction-amber-subtle); color: var(--friction-amber); border: 1px solid rgba(251, 180, 0, 0.3); }
    .tag-crimson { background: var(--blocker-crimson-subtle); color: var(--blocker-crimson); border: 1px solid rgba(255, 75, 95, 0.3); }

    .vector-stats-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--outline-subtle);
    }
    .stat-chip-unit {
      display: flex;
      flex-direction: column;
      gap: 2px;
    }
    .stat-chip-label {
      font-family: var(--font-mono);
      font-size: 9px;
      color: var(--text-muted);
      letter-spacing: 0.05em;
    }
    .stat-chip-value {
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 600;
    }

    /* STAGE 3: Blame-Free Coaching Dispatch Atelier */
    .stage-dispatch {
      padding: 20px 16px;
      background: rgba(16, 19, 26, 0.85);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 14px;
      box-sizing: border-box;
    }
    .channel-pill-toggle {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 3px;
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 8px;
      padding: 2px;
    }
    .channel-btn {
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-family: var(--font-mono);
      font-size: 10px;
      padding: 5px 4px;
      border-radius: 6px;
      cursor: pointer;
      text-align: center;
      transition: all 0.2s ease;
      white-space: nowrap;
    }
    .channel-btn:hover {
      color: var(--text-primary);
    }
    .channel-btn.active {
      background: var(--flow-cyan-subtle);
      color: var(--flow-cyan);
      border: 1px solid rgba(0, 242, 254, 0.3);
      font-weight: 600;
    }

    .dispatch-target-indicator {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 7px 10px;
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 6px;
      font-family: var(--font-mono);
      font-size: 11px;
    }

    .dispatch-canvas-box {
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 8px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      flex: 1;
    }
    .dispatch-prose {
      font-size: 12px;
      line-height: 1.6;
      color: var(--text-primary);
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .dispatch-prose p {
      margin: 0;
    }
    .dispatch-prose .highlight-cyan {
      color: var(--flow-cyan);
      font-weight: 500;
    }
    .dispatch-prose .highlight-amber {
      color: var(--friction-amber);
      font-weight: 500;
    }

    /* 2-Week Bounded Experiment Card */
    .experiment-card-block {
      background: rgba(8, 11, 17, 0.85);
      border: 1px solid rgba(0, 242, 254, 0.3);
      border-radius: 6px;
      padding: 10px;
      display: flex;
      flex-direction: column;
      gap: 5px;
    }
    .experiment-badge-row {
      display: flex;
      justify-content: space-between;
      font-family: var(--font-mono);
      font-size: 9px;
      letter-spacing: 0.05em;
      color: var(--flow-cyan);
      text-transform: uppercase;
    }
    .experiment-hypothesis-text {
      font-size: 11px;
      font-weight: 500;
      color: var(--text-primary);
      line-height: 1.4;
    }
    .experiment-signal-text {
      font-family: var(--font-mono);
      font-size: 10px;
      color: var(--text-muted);
    }

    .dispatch-actions-footer {
      display: flex;
      align-items: center;
      gap: 8px;
      padding-top: 10px;
      border-top: 1px solid var(--outline-subtle);
    }
    .btn-dispatch-copy {
      flex: 1;
      background: var(--flow-cyan);
      color: #00282b;
      font-family: var(--font-body);
      font-weight: 600;
      font-size: 12px;
      padding: 8px 14px;
      border-radius: 16px;
      border: none;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      box-shadow: 0 0 14px var(--flow-cyan-glow);
      transition: all 0.2s ease;
      white-space: nowrap;
    }
    .btn-dispatch-copy:hover {
      box-shadow: 0 0 20px rgba(0, 242, 254, 0.6);
      transform: translateY(-1px);
    }
    .btn-tone-cycle {
      background: var(--bg-surface-high);
      color: var(--text-primary);
      border: 1px solid var(--outline-subtle);
      font-family: var(--font-body);
      font-size: 11px;
      padding: 8px 12px;
      border-radius: 16px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.2s ease;
      white-space: nowrap;
    }
    .btn-tone-cycle:hover {
      border-color: var(--flow-cyan);
      color: var(--flow-cyan);
    }

    /* ==========================================================================
       TAB 2: EXECUTIVE FLASH BRIEF
       ========================================================================== */
    .flash-brief-container {
      padding: 20px 16px;
      max-width: 1200px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 16px;
      box-sizing: border-box;
      width: 100%;
    }
    .flash-score-hero {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 16px;
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 10px;
      flex-wrap: wrap;
      gap: 12px;
    }
    .flash-score-left {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .flash-score-val {
      font-family: var(--font-mono);
      font-size: 32px;
      font-weight: 700;
      color: var(--flow-cyan);
    }
    .vital-signs-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
    }
    @media (max-width: 900px) {
      .vital-signs-grid { grid-template-columns: repeat(2, 1fr); }
    }
    .vital-sign-card {
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 8px;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    /* Cross-Squad Table with Responsive Horizontal Scroll */
    .cross-squad-table-wrap {
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 8px;
      overflow-x: auto;
      width: 100%;
      box-sizing: border-box;
      -webkit-overflow-scrolling: touch;
    }
    table.cross-squad-table {
      width: 100%;
      min-width: 600px;
      border-collapse: collapse;
      text-align: left;
    }
    table.cross-squad-table th {
      background: var(--bg-surface-high);
      font-family: var(--font-mono);
      font-size: 10px;
      letter-spacing: 0.05em;
      color: var(--text-muted);
      padding: 10px 12px;
      border-bottom: 1px solid var(--outline-subtle);
      text-transform: uppercase;
      white-space: nowrap;
    }
    table.cross-squad-table td {
      padding: 10px 12px;
      font-size: 12px;
      border-bottom: 1px solid var(--outline-subtle);
      vertical-align: middle;
      white-space: nowrap;
    }
    table.cross-squad-table tr:hover td {
      background: rgba(255, 255, 255, 0.02);
    }

    /* ==========================================================================
       TAB 3: SETTINGS & CREDENTIALS / HISTORY AUDIT
       ========================================================================== */
    .settings-container {
      padding: 20px 16px;
      max-width: 900px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 16px;
      box-sizing: border-box;
      width: 100%;
    }
    .settings-section-card {
      background: var(--bg-surface-low);
      border: 1px solid var(--outline-subtle);
      border-radius: 8px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .form-group-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
    }
    @media (max-width: 700px) {
      .form-group-grid { grid-template-columns: 1fr; }
    }
    .form-field {
      display: flex;
      flex-direction: column;
      gap: 5px;
    }
    .form-field label {
      font-family: var(--font-mono);
      font-size: 10px;
      color: var(--text-muted);
      letter-spacing: 0.03em;
    }
    .form-field input, .form-field select {
      background: var(--bg-void);
      border: 1px solid var(--outline-mid);
      color: var(--text-primary);
      font-family: var(--font-mono);
      font-size: 12px;
      padding: 7px 10px;
      border-radius: 6px;
      outline: none;
      transition: border-color 0.2s ease;
      width: 100%;
      box-sizing: border-box;
    }
    .form-field input:focus, .form-field select:focus {
      border-color: var(--flow-cyan);
      box-shadow: 0 0 8px var(--flow-cyan-subtle);
    }

    /* Toast Notification */
    .toast-overlay {
      position: fixed;
      bottom: 20px;
      right: 20px;
      background: var(--bg-surface-high);
      border: 1px solid var(--flow-cyan);
      color: var(--text-primary);
      padding: 8px 16px;
      border-radius: 8px;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
      font-size: 12px;
      display: flex;
      align-items: center;
      gap: 8px;
      opacity: 0;
      transform: translateY(10px);
      transition: all 0.25s ease;
      z-index: 999;
      pointer-events: none;
    }
    .toast-overlay.show {
      opacity: 1;
      transform: translateY(0);
      pointer-events: auto;
    }
  </style>
</head>
<body>

  <!-- RESPONSIVE 2-TIER COMMAND HEADER -->
  <header class="command-header">
    <!-- Row 1: Brand + Status + Actions -->
    <div class="header-top-row">
      <div class="brand-cluster">
        <span class="status-beacon-pulse"></span>
        <span class="brand-title">Flow Atelier</span>
        <span class="context-badge" id="header-context-badge">TWG LIVE</span>
      </div>

      <div class="header-actions">
        <button class="action-chip-btn btn-scan" data-action="run-scan" type="button" title="Execute real-time Jira / TWG scan">
          <span class="material-symbols-outlined" style="font-size: 13px;">sync</span>
          Scan
        </button>
        <button class="action-chip-btn" data-action="load-benchmark" type="button" title="Load sample benchmark fixtures">
          <span class="material-symbols-outlined" style="font-size: 13px;">science</span>
          Demo
        </button>
        <button class="action-chip-btn btn-recycle" data-action="recycle-history" type="button" title="Clear scan history and return to fresh empty state">
          <span class="material-symbols-outlined" style="font-size: 13px;">delete_sweep</span>
        </button>
      </div>
    </div>

    <!-- Row 2: Full-Width Segmented Tab Navigation -->
    <div class="header-nav-row">
      <nav class="command-nav">
        <button class="nav-tab-btn active" data-tab="tab-telemetry" type="button">
          <span class="material-symbols-outlined" style="font-size: 14px;">dashboard</span>
          Telemetry
        </button>
        <button class="nav-tab-btn" data-tab="tab-flash-report" type="button">
          <span class="material-symbols-outlined" style="font-size: 14px;">bolt</span>
          Flash Brief
        </button>
        <button class="nav-tab-btn" data-tab="tab-settings" type="button">
          <span class="material-symbols-outlined" style="font-size: 14px;">settings</span>
          Settings
        </button>
      </nav>
    </div>
  </header>

  <!-- QUICK SQUAD SELECTOR BAR -->
  <div class="squad-pill-bar" id="squad-pill-bar" style="display: none;">
    <!-- Rendered dynamically -->
  </div>

  <!-- NARROW-MODE STAGE JUMP NAVIGATION -->
  <div class="stage-jump-bar" id="stage-jump-bar" style="display: none;">
    <button class="stage-jump-btn active" data-jump="stage-telemetry" type="button">01 Telemetry</button>
    <button class="stage-jump-btn" data-jump="stage-constellation" type="button">02 Topology</button>
    <button class="stage-jump-btn" data-jump="stage-dispatch" type="button">03 Dispatch</button>
  </div>

  <!-- MAIN TAB 1: LIVE TELEMETRY DECK -->
  <main id="tab-telemetry" style="display: block;">
    
    <!-- EMPTY STATE HERO (Shown when no squads scanned) -->
    <section class="empty-state-container" id="empty-state-panel" style="display: none;">
      <div class="empty-orb-scanner">
        <div class="orb-ring orb-ring-1"></div>
        <div class="orb-ring orb-ring-2"></div>
        <div class="orb-ring orb-ring-3"></div>
        <div class="orb-center-beacon"></div>
      </div>
      <h2 class="empty-title">No Telemetry Scanned Yet</h2>
      <p class="empty-subtext">
        Connect your Atlassian Jira Cloud instance with your API token to start live diagnostic monitoring, or load the calibrated benchmark fixtures to explore your Flow Atelier.
      </p>
      <div class="empty-action-group">
        <button class="btn-hero-primary" data-action="load-benchmark" type="button">
          <span class="material-symbols-outlined" style="font-size: 16px;">science</span>
          Load Sample Benchmark (4 Squads)
        </button>
        <button class="btn-hero-secondary" data-action="go-settings" type="button">
          <span class="material-symbols-outlined" style="font-size: 16px;">key</span>
          Configure Jira Credentials
        </button>
      </div>
    </section>

    <!-- 3-STAGE SYNCHRONIZED COMMAND DECK -->
    <div class="command-deck-grid" id="active-command-deck" style="display: none;">
      
      <!-- STAGE 1: Flow Telemetry Stream -->
      <section class="stage-telemetry" id="stage-telemetry">
        <div class="stage-header">
          <div>
            <div class="stage-num-tag">01 // STREAM TELEMETRY</div>
            <h2 class="stage-headline">Flow Telemetry</h2>
          </div>
          <div style="font-family: var(--font-mono); font-size: 11px; color: var(--flow-cyan);" id="telemetry-live-clock">
            14:22 UTC
          </div>
        </div>

        <!-- 4 Dimension Cards -->
        <!-- a) Cadence Discipline -->
        <div class="telemetry-card">
          <div class="telemetry-label-row">
            <div class="telemetry-title-group">
              <span class="pill-dot dot-cyan"></span>
              <span>Sprint Cadence Discipline</span>
            </div>
            <span class="telemetry-val-badge val-cyan" id="metric-cadence-val">20 / 25</span>
          </div>
          <div class="metric-track-bar">
            <div class="metric-fill-bar fill-cyan" id="metric-cadence-bar" style="width: 80%;"></div>
          </div>
          <div class="telemetry-meta-row">
            <span>COMMITMENT STABILITY</span>
            <span id="metric-cadence-status">1 OVERDUE (+1D)</span>
          </div>
        </div>

        <!-- b) Concurrency & Aging WIP -->
        <div class="telemetry-card">
          <div class="telemetry-label-row">
            <div class="telemetry-title-group">
              <span class="pill-dot dot-amber"></span>
              <span>Concurrency &amp; Aging WIP</span>
            </div>
            <span class="telemetry-val-badge val-amber" id="metric-wip-val">2 items / 6.0d</span>
          </div>
          <!-- 7-slot timeline gauge -->
          <div class="wip-slot-gauge" id="metric-wip-gauge">
            <div class="wip-slot active-cyan"></div>
            <div class="wip-slot active-cyan"></div>
            <div class="wip-slot active-cyan"></div>
            <div class="wip-slot active-amber"></div>
            <div class="wip-slot active-amber"></div>
            <div class="wip-slot"></div>
            <div class="wip-slot"></div>
          </div>
          <div class="telemetry-meta-row">
            <span>FRICTION DRAG ZONE</span>
            <span id="metric-wip-status">LIMIT: 3 ITEMS</span>
          </div>
        </div>

        <!-- c) Failure Demand Bug % -->
        <div class="telemetry-card">
          <div class="telemetry-label-row">
            <div class="telemetry-title-group">
              <span class="pill-dot dot-crimson"></span>
              <span>Failure Demand Bug %</span>
            </div>
            <span class="telemetry-val-badge val-crimson" id="metric-bug-val">25.0%</span>
          </div>
          <div class="metric-track-bar">
            <div class="metric-fill-bar fill-crimson" id="metric-bug-bar" style="width: 50%;"></div>
          </div>
          <div class="telemetry-meta-row">
            <span>QUEUE FRICTION</span>
            <span id="metric-bug-status">THRESHOLD: 15.0%</span>
          </div>
        </div>

        <!-- d) Backlog Craft Hygiene -->
        <div class="telemetry-card">
          <div class="telemetry-label-row">
            <div class="telemetry-title-group">
              <span class="pill-dot dot-cyan"></span>
              <span>Backlog Craft Hygiene</span>
            </div>
            <span class="telemetry-val-badge val-cyan" id="metric-craft-val">20 / 30</span>
          </div>
          <div class="metric-track-bar">
            <div class="metric-fill-bar fill-cyan" id="metric-craft-bar" style="width: 66%;"></div>
          </div>
          <div class="telemetry-meta-row">
            <span>ACCEPTANCE CRITERIA</span>
            <span id="metric-craft-status">AC: 100% | STALE: 40%</span>
          </div>
        </div>

        <!-- Real-Time Blocker Callouts -->
        <div class="blocker-callout-panel">
          <div class="telemetry-meta-row" style="margin-bottom: 4px;">
            <span>REAL-TIME SYSTEMIC BLOCKERS</span>
            <span style="color: var(--blocker-crimson);" id="blockers-count-badge">ACTIVE</span>
          </div>
          <div id="blockers-list-container">
            <!-- Dynamically populated -->
          </div>
        </div>
      </section>

      <!-- STAGE 2: Systemic Topology Constellation -->
      <section class="stage-constellation" id="stage-constellation">
        <div class="constellation-glow-backdrop"></div>
        <div class="stage-header" style="position: relative; z-index: 10;">
          <div>
            <div class="stage-num-tag">02 // SYSTEMIC TOPOLOGY</div>
            <h2 class="stage-headline">Tactile Constellation</h2>
          </div>
          <div style="font-family: var(--font-mono); font-size: 10px; color: var(--text-muted);">
            VELOCITY VS. LOAD
          </div>
        </div>

        <!-- Orbital SVG Constellation -->
        <div class="constellation-svg-wrapper">
          <svg class="constellation-svg" id="constellation-svg" viewBox="0 0 440 360" aria-label="Squad Health Constellation">
            <!-- Concentric Orbital Target Rings -->
            <circle cx="220" cy="180" r="150" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="1" stroke-dasharray="3 4"/>
            <circle cx="220" cy="180" r="105" fill="none" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>
            <circle cx="220" cy="180" r="55" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>

            <!-- Axes -->
            <line x1="30" y1="180" x2="410" y2="180" stroke="rgba(255,255,255,0.08)" stroke-width="1"/>
            <line x1="220" y1="20" x2="220" y2="340" stroke="rgba(255,255,255,0.08)" stroke-width="1"/>

            <!-- Labels -->
            <text x="220" y="14" fill="#849495" font-family="JetBrains Mono" font-size="9" text-anchor="middle" letter-spacing="0.1em">HIGH VELOCITY</text>
            <text x="220" y="354" fill="#849495" font-family="JetBrains Mono" font-size="9" text-anchor="middle" letter-spacing="0.1em">LOW VELOCITY</text>
            <text x="24" y="176" fill="#849495" font-family="JetBrains Mono" font-size="9" text-anchor="start" letter-spacing="0.1em">LOW LOAD</text>
            <text x="416" y="176" fill="#849495" font-family="JetBrains Mono" font-size="9" text-anchor="end" letter-spacing="0.1em">HIGH LOAD</text>

            <!-- Center Equilibrium Core -->
            <circle cx="220" cy="180" r="5" fill="#00f2fe"/>
            <circle cx="220" cy="180" r="14" fill="none" stroke="rgba(0, 242, 254, 0.4)" stroke-width="1"/>

            <!-- Dynamic Nodes & Leader Lines rendered via JavaScript -->
            <g id="constellation-nodes-group"></g>
          </svg>
        </div>

        <!-- Selected Vector Readout Bar -->
        <div class="vector-readout-card">
          <div class="vector-header-row">
            <div class="vector-squad-title">
              <span class="pill-dot dot-cyan" id="vector-beacon"></span>
              <span id="vector-name">Squad BOP</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);" id="vector-mode">(Scrum)</span>
            </div>
            <span class="status-tag-pill tag-cyan" id="vector-status-pill">HEALTHY WITH FRICTION</span>
          </div>

          <div class="vector-stats-grid">
            <div class="stat-chip-unit">
              <span class="stat-chip-label">HEALTH SCORE</span>
              <span class="stat-chip-value" id="vector-score">72 / 100</span>
            </div>
            <div class="stat-chip-unit">
              <span class="stat-chip-label">MEDIAN CYCLE</span>
              <span class="stat-chip-value" id="vector-cycle">6.0d</span>
            </div>
            <div class="stat-chip-unit">
              <span class="stat-chip-label">FAILURE DEMAND</span>
              <span class="stat-chip-value" id="vector-load">25.0%</span>
            </div>
          </div>
        </div>
      </section>

      <!-- STAGE 3: Blame-Free Coaching Dispatch -->
      <section class="stage-dispatch" id="stage-dispatch">
        <div style="display: flex; flex-direction: column; gap: 12px;">
          <div class="stage-header">
            <div>
              <div class="stage-num-tag">03 // INTERVENTION ATELIER</div>
              <h2 class="stage-headline">Coaching Dispatch</h2>
            </div>
            <span class="context-badge" style="color: var(--flow-cyan); border-color: rgba(0, 242, 254, 0.3);">
              BLAME-FREE
            </span>
          </div>

          <!-- Channel Toggle Pills -->
          <div class="channel-pill-toggle">
            <button class="channel-btn active" data-channel="email" type="button">Email</button>
            <button class="channel-btn" data-channel="slack" type="button">Slack/Teams</button>
            <button class="channel-btn" data-channel="retro" type="button">2-Wk Retro</button>
          </div>

          <!-- Target Indicator -->
          <div class="dispatch-target-indicator">
            <div style="display: flex; align-items: center; gap: 7px; overflow: hidden;">
              <span class="pill-dot dot-cyan" id="dispatch-target-dot"></span>
              <span id="dispatch-target-name" style="text-overflow: ellipsis; overflow: hidden; white-space: nowrap;">Target: BOP (Tech Lead)</span>
            </div>
            <span class="material-symbols-outlined" style="font-size: 15px; color: var(--text-muted); flex-shrink: 0;">tune</span>
          </div>

          <!-- Drafting Canvas -->
          <div class="dispatch-canvas-box">
            <div class="dispatch-prose" id="dispatch-body-text">
              <!-- Prose drafted dynamically -->
            </div>

            <!-- 2-Week Bounded Experiment Card -->
            <div class="experiment-card-block">
              <div class="experiment-badge-row">
                <span>2-WEEK BOUNDED EXPERIMENT</span>
                <span id="experiment-window-tag">SPRINT 08 – 09</span>
              </div>
              <div class="experiment-hypothesis-text" id="experiment-hypothesis-text">
                HYPOTHESIS: Dedicated 45m morning PR pairing window drops review queue &lt; 18h.
              </div>
              <div class="experiment-signal-text" id="experiment-signal-text">
                SUCCESS SIGNAL: Cycle time ≤ 3.0d • Zero PR review aging &gt; 24h
              </div>
            </div>
          </div>
        </div>

        <!-- Action Footer -->
        <div class="dispatch-actions-footer">
          <button class="btn-dispatch-copy" data-action="copy-dispatch" type="button">
            <span class="material-symbols-outlined" id="copy-dispatch-icon" style="font-size: 15px;">content_copy</span>
            <span id="copy-dispatch-label">Copy Dispatch</span>
          </button>
          <button class="btn-tone-cycle" data-action="cycle-tone" type="button" title="Cycle through empathetic, direct, or inquiry coaching tone">
            <span class="material-symbols-outlined" style="font-size: 15px;">refresh</span>
            Tone
          </button>
        </div>
      </section>

    </div>
  </main>

  <!-- MAIN TAB 2: EXECUTIVE FLASH BRIEF -->
  <main id="tab-flash-report" style="display: none;">
    <div class="flash-brief-container">
      
      <div class="flash-score-hero">
        <div class="flash-score-left">
          <div class="stage-num-tag">PORTFOLIO ROLLUP // TRIBE DELIVERY INDEX</div>
          <div class="flash-score-val" id="flash-tribe-score">74.5 / 100</div>
          <div style="font-size: 13px; color: var(--text-muted);" id="flash-tribe-tier">
            Status: HEALTHY WITH SYSTEMIC FRICTION
          </div>
        </div>
        <div>
          <button class="btn-hero-primary" data-action="copy-flash-report" type="button">
            <span class="material-symbols-outlined" style="font-size: 15px;">content_copy</span>
            Copy Markdown
          </button>
        </div>
      </div>

      <!-- Vital Signs Grid -->
      <div class="vital-signs-grid">
        <div class="vital-sign-card">
          <span class="stat-chip-label">MEDIAN CYCLE DAYS</span>
          <span class="stat-chip-value val-cyan" id="vital-cycle">6.1d</span>
          <span style="font-size: 10px; color: var(--text-muted);">Nominal: &lt; 5.0d</span>
        </div>
        <div class="vital-sign-card">
          <span class="stat-chip-label">FAILURE DEMAND BUG %</span>
          <span class="stat-chip-value val-amber" id="vital-bug">32.0%</span>
          <span style="font-size: 10px; color: var(--text-muted);">Warning: &gt; 25.0%</span>
        </div>
        <div class="vital-sign-card">
          <span class="stat-chip-label">ZOMBIE SPRINTS</span>
          <span class="stat-chip-value val-crimson" id="vital-sprints">1 Overdue</span>
          <span style="font-size: 10px; color: var(--text-muted);">Discipline breach</span>
        </div>
        <div class="vital-sign-card">
          <span class="stat-chip-label">STALE BACKLOG RATIO</span>
          <span class="stat-chip-value val-cyan" id="vital-stale">27.3%</span>
          <span style="font-size: 10px; color: var(--text-muted);">Clean benchmark</span>
        </div>
      </div>

      <!-- Cross-Squad Table -->
      <div class="cross-squad-table-wrap">
        <table class="cross-squad-table">
          <thead>
            <tr>
              <th>Squad</th>
              <th>Mode</th>
              <th>Health Score</th>
              <th>Delivery Tier</th>
              <th>Cycle</th>
              <th>Bug %</th>
              <th>Aging WIP</th>
              <th>Top Bottleneck</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody id="cross-squad-tbody">
            <!-- Dynamically populated -->
          </tbody>
        </table>
      </div>

    </div>
  </main>

  <!-- MAIN TAB 3: SETTINGS & HISTORY AUDIT -->
  <main id="tab-settings" style="display: none;">
    <div class="settings-container">
      
      <!-- Atlassian Jira Configuration Card -->
      <div class="settings-section-card">
        <div class="stage-header">
          <div>
            <div class="stage-num-tag">CREDENTIALS // ATLASSIAN TWG</div>
            <h2 class="stage-headline">Jira Cloud Configuration</h2>
          </div>
          <span class="context-badge" id="settings-status-badge">NOT CONFIGURED</span>
        </div>

        <form id="jira-config-form" onsubmit="return false;">
          <div class="form-group-grid">
            <div class="form-field">
              <label for="cfg-base-url">JIRA CLOUD INSTANCE URL</label>
              <input type="url" id="cfg-base-url" placeholder="https://your-domain.atlassian.net" required/>
            </div>
            <div class="form-field">
              <label for="cfg-email">USER EMAIL</label>
              <input type="email" id="cfg-email" placeholder="coach@company.com" required/>
            </div>
            <div class="form-field">
              <label for="cfg-token">API TOKEN (MASKED UPON SAVE)</label>
              <input type="password" id="cfg-token" placeholder="••••••••••••••••"/>
            </div>
            <div class="form-field">
              <label for="cfg-projects">DEFAULT PROJECT KEYS</label>
              <input type="text" id="cfg-projects" placeholder="BOP, SO40, HDG, DRCE"/>
            </div>
            <div class="form-field">
              <label for="cfg-days">ANALYSIS LOOKBACK (DAYS)</label>
              <select id="cfg-days">
                <option value="14">Last 14 Days (1 Sprint)</option>
                <option value="30" selected>Last 30 Days (Standard PI)</option>
                <option value="60">Last 60 Days</option>
                <option value="90">Last 90 Days (Quarterly)</option>
              </select>
            </div>
          </div>

          <div style="display: flex; gap: 10px; margin-top: 14px; flex-wrap: wrap;">
            <button class="btn-hero-primary" data-action="save-jira-config" type="button">
              <span class="material-symbols-outlined" style="font-size: 15px;">save</span>
              Save Credentials
            </button>
            <button class="btn-hero-secondary" data-action="run-scan" type="button">
              <span class="material-symbols-outlined" style="font-size: 15px;">play_arrow</span>
              Run Scan
            </button>
          </div>
        </form>
      </div>

      <!-- Scan History Audit Log & Recycle Card -->
      <div class="settings-section-card">
        <div class="stage-header">
          <div>
            <div class="stage-num-tag">AUDIT LOG // RECYCLE FRESH START</div>
            <h2 class="stage-headline">Scan History &amp; Data Hygiene</h2>
          </div>
          <button class="action-chip-btn btn-recycle" data-action="recycle-history" type="button">
            <span class="material-symbols-outlined" style="font-size: 13px;">delete_forever</span>
            Purge History
          </button>
        </div>

        <div class="cross-squad-table-wrap">
          <table class="cross-squad-table">
            <thead>
              <tr>
                <th>Scan Timestamp</th>
                <th>Source</th>
                <th>Squad Count</th>
                <th>Avg Health</th>
                <th>Window</th>
              </tr>
            </thead>
            <tbody id="history-tbody">
              <!-- Dynamically populated -->
            </tbody>
          </table>
        </div>
      </div>

    </div>
  </main>

  <!-- TOAST NOTIFICATION -->
  <div class="toast-overlay" id="toast-overlay">
    <span class="material-symbols-outlined" style="font-size: 17px; color: var(--flow-cyan);">check_circle</span>
    <span id="toast-message">Action complete</span>
  </div>

  <!-- JAVASCRIPT: EVENT DELEGATION & DYNAMIC ENGINE -->
  <script>
    // Global State Container
    const CockpitState = {
      squads: {},
      activeSquadKey: null,
      channel: 'email',
      toneIndex: 0,
      activeTab: 'tab-telemetry',
      config: {},
      history: []
    };

    // Tone Matrix
    const ToneStyles = ['Empathetic Coaching', 'Direct Engineering Focus', 'Root-Cause Systems Inquiry'];

    // Toast helper
    function showToast(msg, isError = false) {
      const toast = document.getElementById('toast-overlay');
      const text = document.getElementById('toast-message');
      text.textContent = msg;
      toast.style.borderColor = isError ? 'var(--blocker-crimson)' : 'var(--flow-cyan)';
      toast.classList.add('show');
      setTimeout(() => toast.classList.remove('show'), 2400);
    }

    // Switch Main Tabs
    function switchTab(targetTabId) {
      CockpitState.activeTab = targetTabId;
      ['tab-telemetry', 'tab-flash-report', 'tab-settings'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.style.display = (id === targetTabId) ? 'block' : 'none';
      });

      document.querySelectorAll('.nav-tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.getAttribute('data-tab') === targetTabId);
      });

      if (targetTabId === 'tab-flash-report') {
        renderFlashReportView();
      } else if (targetTabId === 'tab-settings') {
        loadSettingsView();
      }
    }

    // Render Empty vs Active Deck
    function updateLayoutVisibility() {
      const squadKeys = Object.keys(CockpitState.squads || {});
      const hasSquads = squadKeys.length > 0;

      const emptyPanel = document.getElementById('empty-state-panel');
      const activeDeck = document.getElementById('active-command-deck');
      const squadBar = document.getElementById('squad-pill-bar');
      const stageJump = document.getElementById('stage-jump-bar');

      if (hasSquads) {
        if (emptyPanel) emptyPanel.style.display = 'none';
        if (activeDeck) activeDeck.style.display = 'grid';
        if (squadBar) squadBar.style.display = 'flex';
        if (stageJump) stageJump.style.display = (window.innerWidth <= 1200) ? 'grid' : 'none';
        
        if (!CockpitState.activeSquadKey || !CockpitState.squads[CockpitState.activeSquadKey]) {
          CockpitState.activeSquadKey = squadKeys[0];
        }
        renderSquadPills();
        renderActiveSquad();
      } else {
        if (emptyPanel) emptyPanel.style.display = 'flex';
        if (activeDeck) activeDeck.style.display = 'none';
        if (squadBar) squadBar.style.display = 'none';
        if (stageJump) stageJump.style.display = 'none';
      }
    }

    // Render Top Squad Pills
    function renderSquadPills() {
      const bar = document.getElementById('squad-pill-bar');
      if (!bar) return;
      bar.innerHTML = '';

      Object.entries(CockpitState.squads).forEach(([key, sq]) => {
        const score = typeof sq.score === 'string' && sq.score.includes('/') ? parseInt(sq.score.split('/')[0]) : (sq.score || 70);
        let dotClass = 'dot-cyan';
        if (score < 65) dotClass = 'dot-crimson';
        else if (score < 80) dotClass = 'dot-amber';

        const btn = document.createElement('button');
        btn.className = 'squad-pill-btn' + (key === CockpitState.activeSquadKey ? ' active' : '');
        btn.setAttribute('data-squad', key);
        btn.type = 'button';
        btn.innerHTML = `<span class="pill-dot ${dotClass}"></span><span>${sq.name || key} (${sq.mode || 'Scrum'}) • ${score}</span>`;
        bar.appendChild(btn);
      });
    }

    // Select Active Squad
    function selectSquad(key) {
      if (!CockpitState.squads[key]) return;
      CockpitState.activeSquadKey = key;
      renderSquadPills();
      renderActiveSquad();
    }

    // Jump to Stage in Narrow View
    function jumpToStage(targetId) {
      const el = document.getElementById(targetId);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
        document.querySelectorAll('.stage-jump-btn').forEach(btn => {
          btn.classList.toggle('active', btn.getAttribute('data-jump') === targetId);
        });
      }
    }

    // Render Active Squad across the 3 Stages
    function renderActiveSquad() {
      const sq = CockpitState.squads[CockpitState.activeSquadKey];
      if (!sq) return;

      const score = typeof sq.score === 'string' && sq.score.includes('/') ? parseInt(sq.score.split('/')[0]) : (sq.score || 70);
      const metrics = sq.metrics || {};
      const dim = sq.dimension_scores || { cadence: 20, flow: 18, issue_mix: 15, ticket_craft: 20 };

      // STAGE 1: Telemetry Stream Update
      document.getElementById('metric-cadence-val').textContent = `${dim.cadence || 20} / 25`;
      document.getElementById('metric-cadence-bar').style.width = `${((dim.cadence || 20) / 25) * 100}%`;
      const overdueSprints = sq.overdue_sprints || [];
      document.getElementById('metric-cadence-status').textContent = overdueSprints.length ? `${overdueSprints.length} OVERDUE SPRINT` : 'NOMINAL SPRINT BOUNDARIES';

      const agingItems = metrics.aging_wip_count ?? 2;
      const medianCycle = metrics.median_cycle_time_days ?? 6.0;
      document.getElementById('metric-wip-val').textContent = `${agingItems} items / ${medianCycle}d`;
      
      // Update 7-slot WIP gauge
      const slots = document.getElementById('metric-wip-gauge').querySelectorAll('.wip-slot');
      slots.forEach((s, idx) => {
        s.className = 'wip-slot';
        if (idx < agingItems) {
          s.classList.add(score < 65 ? 'active-crimson' : (score < 80 ? 'active-amber' : 'active-cyan'));
        }
      });
      document.getElementById('metric-wip-status').textContent = `LIMIT: 3 ITEMS • MEDIAN: ${medianCycle}D`;

      const bugRatio = metrics.bug_ratio_pct ?? (sq.bug_ratio || 25.0);
      document.getElementById('metric-bug-val').textContent = `${Number(bugRatio).toFixed(1)}%`;
      document.getElementById('metric-bug-bar').style.width = `${Math.min(100, bugRatio * 2)}%`;
      document.getElementById('metric-bug-status').textContent = bugRatio > 25 ? 'CRITICAL BOTTLENECK' : 'THRESHOLD: 15.0%';

      const craftScore = dim.ticket_craft || 20;
      document.getElementById('metric-craft-val').textContent = `${craftScore} / 30`;
      document.getElementById('metric-craft-bar').style.width = `${(craftScore / 30) * 100}%`;
      document.getElementById('metric-craft-status').textContent = `AC: ${metrics.acceptance_criteria_rate_pct ?? 100}% | STALE: ${metrics.stale_backlog_pct ?? 30}%`;

      // Render Blockers List
      const blockersBox = document.getElementById('blockers-list-container');
      blockersBox.innerHTML = '';
      const blockers = sq.chronic_blockers || [];
      if (blockers.length === 0) {
        blockersBox.innerHTML = `<div style="font-family: var(--font-mono); font-size: 11px; color: var(--flow-cyan); padding: 8px;">✓ Zero chronic blockers detected</div>`;
      } else {
        blockers.forEach((blk, idx) => {
          const bName = typeof blk === 'object' ? (blk.summary || blk.key) : String(blk);
          const bSev = idx === 0 ? 'P0' : 'P1';
          const row = document.createElement('div');
          row.className = 'blocker-item-row';
          row.innerHTML = `
            <div class="blocker-name-text">
              <span class="pill-dot ${idx === 0 ? 'dot-crimson' : 'dot-amber'}"></span>
              <span title="${bName}">${bName}</span>
            </div>
            <span class="badge-severity-${bSev.toLowerCase()}">${bSev}</span>
          `;
          blockersBox.appendChild(row);
        });
      }

      // STAGE 2: Constellation Vector Update
      document.getElementById('vector-name').textContent = sq.name || CockpitState.activeSquadKey;
      document.getElementById('vector-mode').textContent = `(${sq.mode || 'Scrum'})`;
      document.getElementById('vector-score').textContent = `${score} / 100`;
      document.getElementById('vector-cycle').textContent = `${medianCycle}d`;
      document.getElementById('vector-load').textContent = `${Number(bugRatio).toFixed(1)}%`;
      
      const beacon = document.getElementById('vector-beacon');
      const pill = document.getElementById('vector-status-pill');
      if (score < 65) {
        beacon.className = 'pill-dot dot-crimson';
        pill.className = 'status-tag-pill tag-crimson';
        pill.textContent = 'BOTTLENECKED';
      } else if (score < 80) {
        beacon.className = 'pill-dot dot-amber';
        pill.className = 'status-tag-pill tag-amber';
        pill.textContent = 'HEALTHY W/ FRICTION';
      } else {
        beacon.className = 'pill-dot dot-cyan';
        pill.className = 'status-tag-pill tag-cyan';
        pill.textContent = 'OPTIMAL FLOW';
      }

      renderConstellationNodes();

      // STAGE 3: Dispatch Studio Update
      renderDispatchStudio();
    }

    // Render Constellation Nodes in SVG
    function renderConstellationNodes() {
      const g = document.getElementById('constellation-nodes-group');
      if (!g) return;
      g.innerHTML = '';

      const squads = Object.entries(CockpitState.squads);
      if (squads.length === 0) return;

      const angles = [
        { x: 130, y: 105 },
        { x: 310, y: 130 },
        { x: 325, y: 255 },
        { x: 120, y: 245 },
        { x: 220, y: 80 },
        { x: 220, y: 280 }
      ];

      squads.forEach(([key, sq], idx) => {
        const pt = angles[idx % angles.length];
        const isSelected = key === CockpitState.activeSquadKey;
        const score = typeof sq.score === 'string' && sq.score.includes('/') ? parseInt(sq.score.split('/')[0]) : (sq.score || 70);
        
        let color = '#00f2fe';
        let glowColor = 'rgba(0, 242, 254, 0.4)';
        if (score < 65) { color = '#ffb4ab'; glowColor = 'rgba(255, 75, 95, 0.4)'; }
        else if (score < 80) { color = '#fbb400'; glowColor = 'rgba(251, 180, 0, 0.4)'; }

        // Leader line to center
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', '220');
        line.setAttribute('y1', '180');
        line.setAttribute('x2', String(pt.x));
        line.setAttribute('y2', String(pt.y));
        line.setAttribute('stroke', isSelected ? color : 'rgba(255,255,255,0.15)');
        line.setAttribute('stroke-width', isSelected ? '1.5' : '1');
        line.setAttribute('stroke-dasharray', isSelected ? 'none' : '2 2');
        g.appendChild(line);

        // Node group
        const nodeG = document.createElementNS('http://www.w3.org/2000/svg', 'g');
        nodeG.setAttribute('class', 'node-group');
        nodeG.setAttribute('data-squad', key);

        if (isSelected) {
          const ring = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
          ring.setAttribute('cx', String(pt.x));
          ring.setAttribute('cy', String(pt.y));
          ring.setAttribute('r', '22');
          ring.setAttribute('fill', 'none');
          ring.setAttribute('stroke', color);
          ring.setAttribute('stroke-width', '1.5');
          ring.setAttribute('stroke-dasharray', '3 3');
          nodeG.appendChild(ring);
        }

        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        circle.setAttribute('cx', String(pt.x));
        circle.setAttribute('cy', String(pt.y));
        circle.setAttribute('r', isSelected ? '9' : '6');
        circle.setAttribute('fill', color);
        circle.setAttribute('filter', `drop-shadow(0 0 6px ${glowColor})`);
        nodeG.appendChild(circle);

        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', String(pt.x));
        text.setAttribute('y', String(pt.y - 13));
        text.setAttribute('fill', isSelected ? '#ffffff' : '#849495');
        text.setAttribute('font-family', 'DM Sans');
        text.setAttribute('font-size', '11');
        text.setAttribute('font-weight', isSelected ? '600' : '400');
        text.setAttribute('text-anchor', 'middle');
        text.textContent = sq.name || key;
        nodeG.appendChild(text);

        g.appendChild(nodeG);
      });
    }

    // Render Dispatch Studio Copy & Experiment
    function renderDispatchStudio() {
      const sq = CockpitState.squads[CockpitState.activeSquadKey];
      if (!sq) return;

      const score = typeof sq.score === 'string' && sq.score.includes('/') ? parseInt(sq.score.split('/')[0]) : (sq.score || 70);
      const metrics = sq.metrics || {};
      const cycle = metrics.median_cycle_time_days ?? 6.0;
      const bugPct = metrics.bug_ratio_pct ?? (sq.bug_ratio || 25.0);
      const sName = sq.name || CockpitState.activeSquadKey;
      const topBottleneck = sq.top_bottleneck || (sq.chronic_blockers && sq.chronic_blockers[0]) || 'PR review queue latency';
      const bText = typeof topBottleneck === 'object' ? (topBottleneck.summary || topBottleneck.key) : String(topBottleneck);

      document.getElementById('dispatch-target-name').textContent = `Target: ${sName} (${sq.mode || 'Scrum'})`;
      
      const bodyEl = document.getElementById('dispatch-body-text');
      const channel = CockpitState.channel;
      const tone = CockpitState.toneIndex;

      let p1 = '', p2 = '', hyp = '', sig = '';

      if (channel === 'email') {
        if (tone === 0) {
          p1 = `Team &mdash; reviewing our delivery flow telemetry this week, <span class="highlight-cyan">${sName}</span> is operating at a <strong>${cycle}d median cycle time</strong> with <strong>${Number(bugPct).toFixed(1)}% failure demand</strong>.`;
          p2 = `This is a classic queuing friction pattern around <em>${bText}</em>. To protect focus and reduce cognitive context-switching, let&rsquo;s test a lightweight, blame-free bounded adjustment for the next sprint.`;
        } else if (tone === 1) {
          p1 = `Tech Lead &mdash; objective radar telemetry flags systemic drag on <span class="highlight-amber">${sName}</span>: review latency is pacing at ${cycle} days with ${Number(bugPct).toFixed(1)}% bug triage.`;
          p2 = `Rather than increasing capacity or pushing harder, our priority is capping concurrency around <em>${bText}</em> to unlock uninterrupted maker time.`;
        } else {
          p1 = `Collaborative inquiry for <span class="highlight-cyan">${sName}</span>: radar indicators highlight an aging WIP accumulation at ${bText}.`;
          p2 = `What systemic bottleneck or handoff friction is creating this queue, and how can we eliminate one friction point during this 14-day cycle?`;
        }
        hyp = `HYPOTHESIS: Pairing on ${bText.substring(0, 36)} for 45m daily drops queue latency below 24h.`;
        sig = `SUCCESS SIGNAL: Cycle time ≤ ${(cycle * 0.7).toFixed(1)}d • Failure demand &lt; 15%`;

      } else if (channel === 'slack') {
        p1 = `<span style="font-family: var(--font-mono); color: var(--flow-cyan);">#channel-ping // ${sName.toLowerCase().replace(/[^a-z0-9]/g, '-')}</span>`;
        p2 = `Hey team! Flow telemetry shows our median cycle at <strong>${cycle}d</strong> with focus drag on <em>${bText}</em>. Zero blame &mdash; let&rsquo;s try a 14-day experiment to drop review latency and clear the queue together! 🙌`;
        hyp = `HYPOTHESIS: Daily PR triage window at 10:00 AM unlocks downstream delivery.`;
        sig = `SIGNAL: Aging WIP &lt; 2 items.`;

      } else { // 2-Wk Retro
        p1 = `<span style="font-family: var(--font-mono); color: var(--flow-cyan);">RETROSPECTIVE PROMPT // SPRINT 08</span>`;
        p2 = `&ldquo;Looking at our ${cycle}d cycle time and friction around ${bText}, where did engineers feel the heaviest cognitive drag, and what single guardrail can we test for two weeks?&rdquo;`;
        hyp = `EXPERIMENT: Bounded WIP limit of 2 items in progress per engineer.`;
        sig = `EVALUATION: Retro check-in after 14 days.`;
      }

      bodyEl.innerHTML = `<p>${p1}</p><p style="color: var(--text-muted);">${p2}</p>`;
      document.getElementById('experiment-hypothesis-text').textContent = hyp;
      document.getElementById('experiment-signal-text').textContent = sig;
    }

    // Copy Current Dispatch to Clipboard
    function copyDispatch() {
      const bodyText = document.getElementById('dispatch-body-text').innerText;
      const hypText = document.getElementById('experiment-hypothesis-text').innerText;
      const sigText = document.getElementById('experiment-signal-text').innerText;
      const fullText = `${bodyText}\n\n${hypText}\n${sigText}`;

      if (navigator.clipboard) {
        navigator.clipboard.writeText(fullText).catch(() => {});
      }
      const label = document.getElementById('copy-dispatch-label');
      const icon = document.getElementById('copy-dispatch-icon');
      label.textContent = 'Copied!';
      icon.textContent = 'check';
      showToast('Coaching dispatch copied to clipboard!');
      setTimeout(() => {
        label.textContent = 'Copy Dispatch';
        icon.textContent = 'content_copy';
      }, 2000);
    }

    // Cycle Tone
    function cycleTone() {
      CockpitState.toneIndex = (CockpitState.toneIndex + 1) % ToneStyles.length;
      renderDispatchStudio();
      showToast(`Tone: ${ToneStyles[CockpitState.toneIndex]}`);
    }

    // Render Flash Report View
    async function renderFlashReportView() {
      try {
        const res = await fetch('/api/flash-report');
        const data = await res.json();
        
        document.getElementById('flash-tribe-score').textContent = `${data.tribe_delivery_score || 0} / 100`;
        document.getElementById('flash-tribe-tier').textContent = `Status: ${data.tier || 'NO DATA'}`;

        const vitals = data.vital_signs || {};
        document.getElementById('vital-cycle').textContent = `${vitals.median_cycle_days || 0}d`;
        document.getElementById('vital-bug').textContent = `${vitals.failure_demand_pct || 0}%`;
        document.getElementById('vital-sprints').textContent = `${vitals.zombie_sprints || 0} Overdue`;
        document.getElementById('vital-stale').textContent = `${vitals.stale_backlog_pct || 0}%`;

        const tbody = document.getElementById('cross-squad-tbody');
        tbody.innerHTML = '';

        const squads = data.squads || {};
        Object.entries(squads).forEach(([key, sq]) => {
          const score = typeof sq.score === 'string' && sq.score.includes('/') ? parseInt(sq.score.split('/')[0]) : (sq.score || 70);
          const metrics = sq.metrics || {};
          const tr = document.createElement('tr');
          tr.innerHTML = `
            <td style="font-weight: 600;">${sq.name || key}</td>
            <td><span class="context-badge">${sq.mode || 'Scrum'}</span></td>
            <td style="font-family: var(--font-mono); font-weight: 600; color: ${score < 65 ? 'var(--blocker-crimson)' : (score < 80 ? 'var(--friction-amber)' : 'var(--flow-cyan)')};">${score}/100</td>
            <td><span class="status-tag-pill ${score < 65 ? 'tag-crimson' : (score < 80 ? 'tag-amber' : 'tag-cyan')}">${sq.tier || 'Nominal'}</span></td>
            <td style="font-family: var(--font-mono);">${metrics.median_cycle_time_days ?? 6.0}d</td>
            <td style="font-family: var(--font-mono);">${metrics.bug_ratio_pct ?? 25.0}%</td>
            <td style="font-family: var(--font-mono);">${metrics.aging_wip_count ?? 2}</td>
            <td style="font-size: 11px; color: var(--text-muted); max-width: 180px; text-overflow: ellipsis; overflow: hidden; white-space: nowrap;">${sq.top_bottleneck || 'PR Review queue'}</td>
            <td>
              <button class="action-chip-btn" data-action="quick-focus" data-squad="${key}" type="button">Focus</button>
            </td>
          `;
          tbody.appendChild(tr);
        });
      } catch (err) {
        showToast('Failed to load flash report', true);
      }
    }

    // Copy Flash Report Markdown
    async function copyFlashReport() {
      try {
        const res = await fetch('/api/flash-report');
        const data = await res.json();
        let md = `# Executive Flash Report — Tribe Delivery Health\n`;
        md += `**Generated**: ${data.generated_at || 'Today'} | **Tribe Score**: ${data.tribe_delivery_score}/100 (${data.tier})\n\n`;
        md += `### Vital Signs\n`;
        md += `- **Median Cycle Days**: ${data.vital_signs?.median_cycle_days}d\n`;
        md += `- **Failure Demand Bug %**: ${data.vital_signs?.failure_demand_pct}%\n`;
        md += `- **Zombie Sprints**: ${data.vital_signs?.zombie_sprints}\n`;
        md += `- **Stale Backlog**: ${data.vital_signs?.stale_backlog_pct}%\n\n`;
        md += `### Squad Overview\n`;
        Object.entries(data.squads || {}).forEach(([k, sq]) => {
          md += `- **${sq.name || k}** (${sq.mode}): Score ${sq.score} | Bottleneck: ${sq.top_bottleneck || 'None'}\n`;
        });

        if (navigator.clipboard) {
          navigator.clipboard.writeText(md).catch(() => {});
        }
        showToast('Flash Report Markdown copied to clipboard!');
      } catch (e) {
        showToast('Error exporting markdown', true);
      }
    }

    // Load Settings View & History Table
    async function loadSettingsView() {
      try {
        const [cfgRes, histRes] = await Promise.all([
          fetch('/api/config'),
          fetch('/api/history')
        ]);
        const cfg = await cfgRes.json();
        const hist = await histRes.json();

        CockpitState.config = cfg;
        document.getElementById('cfg-base-url').value = cfg.jira_base_url || '';
        document.getElementById('cfg-email').value = cfg.jira_email || '';
        document.getElementById('cfg-token').value = '';
        document.getElementById('cfg-token').placeholder = cfg.has_token ? cfg.token_masked : 'Enter Jira API token';
        document.getElementById('cfg-projects').value = cfg.default_projects || '';
        document.getElementById('cfg-days').value = String(cfg.days || 30);

        const badge = document.getElementById('settings-status-badge');
        if (cfg.is_configured) {
          badge.textContent = 'CONNECTED';
          badge.style.color = 'var(--flow-cyan)';
          badge.style.borderColor = 'rgba(0, 242, 254, 0.4)';
        } else {
          badge.textContent = 'TOKEN REQUIRED';
          badge.style.color = 'var(--friction-amber)';
          badge.style.borderColor = 'rgba(251, 180, 0, 0.4)';
        }

        // Render History Table
        const tbody = document.getElementById('history-tbody');
        tbody.innerHTML = '';
        const items = hist.history || [];
        if (items.length === 0) {
          tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: var(--text-muted); padding: 14px;">Zero historical scan records.</td></tr>`;
        } else {
          items.forEach(h => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
              <td style="font-family: var(--font-mono);">${h.timestamp || 'Just now'}</td>
              <td>${h.source || 'Live Jira'}</td>
              <td style="font-family: var(--font-mono);">${h.squads_count || 0} squads</td>
              <td style="font-family: var(--font-mono); color: var(--flow-cyan); font-weight: 600;">${h.avg_score || 0}/100</td>
              <td style="font-family: var(--font-mono);">${h.days || 30}d</td>
            `;
            tbody.appendChild(tr);
          });
        }
      } catch (e) {
        showToast('Failed to load settings', true);
      }
    }

    // Save Jira Config
    async function saveJiraConfig() {
      const payload = {
        jira_base_url: document.getElementById('cfg-base-url').value.trim(),
        jira_email: document.getElementById('cfg-email').value.trim(),
        jira_api_token: document.getElementById('cfg-token').value.trim(),
        default_projects: document.getElementById('cfg-projects').value.trim(),
        days: parseInt(document.getElementById('cfg-days').value) || 30
      };

      try {
        const res = await fetch('/api/config', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (res.ok) {
          showToast('Credentials saved successfully!');
          loadSettingsView();
        } else {
          showToast(data.error || 'Failed to save config', true);
        }
      } catch (e) {
        showToast('Error saving credentials', true);
      }
    }

    // Run Scan
    async function runScan() {
      showToast('Executing radar scan...');
      try {
        const res = await fetch('/api/scan', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({})
        });
        const data = await res.json();
        if (data.status === 'needs_auth') {
          showToast(data.error, true);
          switchTab('tab-settings');
          return;
        }
        if (res.ok && data.squads) {
          CockpitState.squads = data.squads;
          updateLayoutVisibility();
          switchTab('tab-telemetry');
          showToast(`Radar scan completed: ${Object.keys(data.squads).length} squads active!`);
        } else {
          showToast(data.error || 'Scan failed', true);
        }
      } catch (e) {
        showToast('Error executing scan', true);
      }
    }

    // Load Sample Benchmark
    async function loadBenchmark() {
      showToast('Loading benchmark squads...');
      try {
        const res = await fetch('/api/demo', { method: 'POST' });
        const data = await res.json();
        if (res.ok && data.squads) {
          CockpitState.squads = data.squads;
          updateLayoutVisibility();
          switchTab('tab-telemetry');
          showToast('Loaded calibrated sample benchmark (4 squads)!');
        } else {
          showToast('Failed to load benchmark', true);
        }
      } catch (e) {
        showToast('Error loading benchmark', true);
      }
    }

    // Recycle History and Reset
    async function recycleHistory() {
      if (!confirm('Recycle all historical scans and reset to a clean slate?')) return;
      try {
        const res = await fetch('/api/history/clear', { method: 'POST' });
        if (res.ok) {
          CockpitState.squads = {};
          CockpitState.activeSquadKey = null;
          updateLayoutVisibility();
          switchTab('tab-telemetry');
          showToast('All scan history recycled. Clean slate active.');
        } else {
          showToast('Failed to recycle history', true);
        }
      } catch (e) {
        showToast('Error recycling history', true);
      }
    }

    // Initial Fetch & Boot
    async function initCockpit() {
      try {
        const res = await fetch('/api/squads');
        const data = await res.json();
        CockpitState.squads = data.squads || {};
        updateLayoutVisibility();
      } catch (e) {
        console.warn('Initial fetch squads failed, rendering empty state:', e);
        updateLayoutVisibility();
      }
    }

    // Window Resize Handler for Dynamic Stage Jump visibility
    window.addEventListener('resize', () => {
      const stageJump = document.getElementById('stage-jump-bar');
      const hasSquads = Object.keys(CockpitState.squads || {}).length > 0;
      if (stageJump) {
        stageJump.style.display = (hasSquads && window.innerWidth <= 1200) ? 'grid' : 'none';
      }
    });

    // Centralized DOM Event Delegation
    document.addEventListener('click', (ev) => {
      const target = ev.target;
      
      // Tab navigation
      const tabBtn = target.closest('[data-tab]');
      if (tabBtn) {
        switchTab(tabBtn.getAttribute('data-tab'));
        return;
      }

      // Stage jump navigation (narrow mode)
      const jumpBtn = target.closest('[data-jump]');
      if (jumpBtn) {
        jumpToStage(jumpBtn.getAttribute('data-jump'));
        return;
      }

      // Squad pill or SVG node selection
      const squadBtn = target.closest('[data-squad]');
      if (squadBtn) {
        selectSquad(squadBtn.getAttribute('data-squad'));
        return;
      }

      // Channel pill toggle
      const chanBtn = target.closest('[data-channel]');
      if (chanBtn) {
        CockpitState.channel = chanBtn.getAttribute('data-channel');
        document.querySelectorAll('[data-channel]').forEach(b => {
          b.classList.toggle('active', b.getAttribute('data-channel') === CockpitState.channel);
        });
        renderDispatchStudio();
        return;
      }

      // Action triggers
      const actionEl = target.closest('[data-action]');
      if (actionEl) {
        const action = actionEl.getAttribute('data-action');
        if (action === 'copy-dispatch') copyDispatch();
        else if (action === 'cycle-tone') cycleTone();
        else if (action === 'copy-flash-report') copyFlashReport();
        else if (action === 'save-jira-config') saveJiraConfig();
        else if (action === 'run-scan') runScan();
        else if (action === 'load-benchmark') loadBenchmark();
        else if (action === 'recycle-history') recycleHistory();
        else if (action === 'go-settings') switchTab('tab-settings');
        else if (action === 'quick-focus') {
          const sqKey = actionEl.getAttribute('data-squad');
          switchTab('tab-telemetry');
          selectSquad(sqKey);
        }
      }
    });

    // Boot on DOM Ready
    window.addEventListener('DOMContentLoaded', initCockpit);
  </script>
</body>
</html>
"""

def main():
    print(f"Generating Responsive Anti-Generic Cockpit UI ({len(HTML_CONTENT)} bytes)...")
    for p in TARGET_FILES:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(HTML_CONTENT, encoding="utf-8")
        print(f"✓ Wrote {p}")
    print("SUCCESS: Responsive Cockpit UI synchronized across all target paths.")

if __name__ == "__main__":
    main()
