// chris.crossett.net — chart helper on Apache ECharts (vendor/echarts.min.js,
// a trimmed build: see tools/echarts_entry.js before using a new chart type).
//
// Every chart on the site goes through SiteChart.render(el, spec):
//  * colours come from CSS custom properties (css/style.css), so a chart
//    follows the light/dark toggle — it re-renders on 'themechange';
//  * series colours are the validated categorical palette, assigned in fixed
//    order by entity (series-1 = the plan, series-2 = status quo / current);
//  * a "Show the data" table is generated under every chart from the same
//    data, so no value is reachable only by hovering (and colour is never the
//    only identity channel);
//  * if ECharts failed to load, the chart says so instead of staying blank.
(function () {
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const tokens = () => ({
    surface: css('--chart-surface'), ink: css('--chart-ink'), ink2: css('--chart-ink-2'),
    grid: css('--chart-grid'), axis: css('--chart-axis'),
    series: [1, 2, 3, 4, 5].map((i) => css('--series-' + i)),
    font: 'Inter, system-ui, -apple-system, "Segoe UI", sans-serif',
  });

  const fmt = {
    t1: (v) => (v == null ? '—' : '$' + Number(v).toFixed(1) + 'T'),
    t2: (v) => (v == null ? '—' : (v < 0 ? '−' : '') + '$' + Math.abs(Number(v)).toFixed(2) + 'T'),
    b: (v) => (v == null ? '—' : '$' + Math.round(Number(v)).toLocaleString('en-US') + 'B'),
  };

  function buildTable(el, spec) {
    const holder = document.createElement('details');
    holder.className = 'chart-table';
    const sum = document.createElement('summary');
    sum.textContent = 'Show the data';
    holder.appendChild(sum);
    const table = document.createElement('table');
    const thead = table.createTHead().insertRow();
    [spec.table?.firstHeader || '', ...spec.series.map((s) => s.name)].forEach((h) => {
      const th = document.createElement('th'); th.textContent = h; thead.appendChild(th);
    });
    const tb = table.createTBody();
    const f = fmt[spec.format] || ((v) => String(v));
    spec.categories.forEach((c, i) => {
      if (spec.table?.rows && !spec.table.rows(c, i)) return;
      const r = tb.insertRow();
      const th = document.createElement('td'); th.textContent = c; r.appendChild(th);
      spec.series.forEach((s) => { const td = r.insertCell(); td.textContent = f(s.data[i]); });
    });
    holder.appendChild(table);
    el.insertAdjacentElement('afterend', holder);
  }

  // Round up to 1, 2 or 5 times a power of ten.
  function niceCeil(x) {
    const p = Math.pow(10, Math.floor(Math.log10(x)));
    return [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].map((m) => m * p).find((n) => n >= x);
  }

  function option(spec, t, width) {
    const f = fmt[spec.format] || ((v) => String(v));
    const horizontal = spec.type === 'hbar';
    const cat = { type: 'category', data: spec.categories, boundaryGap: spec.type !== 'line',
      axisLine: { lineStyle: { color: t.axis } }, axisTick: { show: false },
      axisLabel: Object.assign({ color: t.ink2, fontFamily: t.font, fontSize: 12, hideOverlap: true },
        // Horizontal bars: category names wrap inside a third of the chart, so a
        // long name cannot squeeze the bars off a phone screen.
        horizontal ? { width: Math.max(90, Math.min(200, Math.round((width || 600) * 0.32))), overflow: 'break', lineHeight: 15 } : {}) };
    const val = { type: 'value', name: spec.yName || '', nameLocation: 'end', nameGap: 14,
      nameTextStyle: { color: t.ink2, fontFamily: t.font, fontSize: 12, align: horizontal ? 'right' : 'left' },
      min: spec.yMin, splitNumber: 5,
      // Horizontal bars with value labels: leave headroom so the label at the
      // end of the longest bar is not cut off on narrow screens.
      max: spec.yMax !== undefined ? spec.yMax : (horizontal && spec.series.some((s) => s.labels) ? (v) => niceCeil(v.max * 1.2) : undefined),
      splitLine: { lineStyle: { color: t.grid, width: 1 } },
      axisLabel: { color: t.ink2, fontFamily: t.font, fontSize: 12, formatter: spec.axisFormat || ((v) => v), hideOverlap: true,
        // Every bar carries its own value label, so the value axis numbers are
        // redundant and, on a phone, collide.
        show: !(horizontal && spec.series.some((s) => s.labels)) } };
    const series = spec.series.map((s, i) => {
      const color = t.series[(s.slot || i + 1) - 1];
      const base = { name: s.name, data: s.data, itemStyle: { color }, emphasis: { focus: 'series' } };
      if (spec.type === 'line') {
        return Object.assign(base, {
          type: 'line', smooth: 0.25, showSymbol: false, symbolSize: 9,
          lineStyle: { width: 2, color, type: s.dashed ? [6, 4] : 'solid' },
          areaStyle: s.area ? { color, opacity: 0.1 } : undefined,
          endLabel: s.endLabel ? { show: true, color: t.ink, fontFamily: t.font, fontWeight: 600, formatter: s.endLabel } : undefined,
          markPoint: s.marks ? { symbol: 'circle', symbolSize: 10, itemStyle: { color, borderColor: t.surface, borderWidth: 2 },
            label: { show: true, position: 'top', color: t.ink, fontFamily: t.font, fontWeight: 600, fontSize: 12, formatter: (p) => p.name },
            data: s.marks.map((m) => ({ name: m.label, coord: [m.x, m.y] })) } : undefined,
        });
      }
      return Object.assign(base, {
        type: 'bar', stack: s.stack, barMaxWidth: 24, barGap: '20%',
        itemStyle: { color, borderRadius: horizontal ? [0, 4, 4, 0] : (s.stack ? 0 : [4, 4, 0, 0]),
          borderColor: s.stack ? t.surface : undefined, borderWidth: s.stack ? 1 : 0 },
        label: s.labels ? { show: true, position: horizontal ? 'right' : 'top', color: t.ink, fontFamily: t.font, fontSize: 12, fontWeight: 600, formatter: (p) => f(p.value) } : undefined,
      });
    });
    // grid.top leaves room for the legend; more than 3 series can wrap to 2 lines.
    return {
      animationDuration: 500,
      textStyle: { fontFamily: t.font },
      grid: { left: 8, right: spec.rightPad || 24, top: spec.series.length > 3 ? 92 : spec.series.length > 1 ? 64 : 40, bottom: 8, containLabel: true },
      legend: spec.series.length > 1 ? { top: 0, left: 0, icon: spec.type === 'line' ? 'rect' : 'roundRect', itemWidth: 16, itemHeight: spec.type === 'line' ? 3 : 10,
        textStyle: { color: t.ink2, fontFamily: t.font, fontSize: 12 } } : undefined,
      tooltip: { trigger: 'axis', axisPointer: { type: spec.type === 'line' ? 'line' : 'shadow', lineStyle: { color: t.axis } },
        backgroundColor: t.surface, borderColor: t.grid, textStyle: { color: t.ink, fontFamily: t.font, fontSize: 13 },
        valueFormatter: (v) => f(v), extraCssText: 'box-shadow:0 4px 16px rgba(0,0,0,.18);border-radius:8px;' },
      xAxis: horizontal ? val : cat,
      yAxis: horizontal ? Object.assign(cat, { inverse: true }) : val,
      series,
      aria: { enabled: true, label: { description: spec.aria } },
    };
  }

  const charts = [];
  function render(el, spec) {
    if (!el) return;
    if (typeof echarts === 'undefined') {
      el.innerHTML = '<div class="chart-missing">The chart could not load. The figures are in the table below.</div>';
      el.style.height = 'auto';
      buildTable(el, spec);
      el.nextElementSibling.open = true;
      return;
    }
    const chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption(option(spec, tokens(), el.clientWidth));
    charts.push({ el, chart, spec });
    if (spec.table !== false) buildTable(el, spec);
    return chart;
  }
  // Replace a chart's data (e.g. from a slider) and rebuild its table view.
  function update(el, spec) {
    const entry = charts.find((c) => c.el === el);
    if (!entry) return render(el, spec);
    entry.spec = spec;
    entry.chart.setOption(option(spec, tokens(), el.clientWidth), true);
    const next = el.nextElementSibling;
    if (next && next.classList.contains('chart-table')) { const open = next.open; next.remove(); buildTable(el, spec); el.nextElementSibling.open = open; }
  }
  window.addEventListener('themechange', () => charts.forEach(({ el, chart, spec }) => chart.setOption(option(spec, tokens(), el.clientWidth), true)));
  let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => charts.forEach(({ el, chart, spec }) => { chart.resize(); if (spec.type === 'hbar') chart.setOption(option(spec, tokens(), el.clientWidth), true); }), 120); });

  window.SiteChart = { render, update, fmt };
})();
