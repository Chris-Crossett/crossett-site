// Source for vendor/echarts.min.js: only the ECharts 5.6.0 parts that js/charts.js uses.
// A new chart type or component must be added here, then rebuilt from a folder with echarts@5.6.0 and esbuild:
//   esbuild echarts_entry.js --bundle --minify --define:process.env.NODE_ENV='"production"' --legal-comments=inline --outfile=vendor/echarts.min.js
import * as echarts from 'echarts/core';
import { LineChart, BarChart } from 'echarts/charts';
import { GridComponent, TooltipComponent, LegendComponent, MarkPointComponent, AriaComponent } from 'echarts/components';
import { SVGRenderer } from 'echarts/renderers';
echarts.use([LineChart, BarChart, GridComponent, TooltipComponent, LegendComponent, MarkPointComponent, AriaComponent, SVGRenderer]);
window.echarts = echarts;
