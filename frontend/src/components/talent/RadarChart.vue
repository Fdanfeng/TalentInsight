<template>
  <div :ref="'chart-' + _uid" :style="{ width: '100%', height: height + 'px' }"></div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'RadarChart',
  props: {
    data: { type: Array, default: () => [] },
    labels: { type: Array, default: () => [] },
    max: { type: Number, default: 100 },
    name: { type: String, default: '' },
    height: { type: Number, default: 300 },
  },
  data() { return { chart: null } },
  mounted() { this.initChart() },
  beforeDestroy() { if (this.chart) this.chart.dispose() },
  watch: { data: 'updateChart', labels: 'updateChart' },
  methods: {
    initChart() {
      this.chart = echarts.init(this.$refs['chart-' + this._uid])
      this.updateChart()
      window.addEventListener('resize', () => this.chart?.resize())
    },
    updateChart() {
      if (!this.chart || !this.data.length) return
      this.chart.setOption({
        radar: {
          indicator: this.labels.map(l => ({ name: l, max: this.max })),
          center: ['50%', '50%'],
          radius: '65%',
        },
        series: [{
          type: 'radar',
          data: [{ value: this.data, name: this.name,
            areaStyle: { color: 'rgba(37,99,235,0.15)' },
            lineStyle: { color: '#2563EB', width: 2 },
            itemStyle: { color: '#2563EB' },
          }],
        }],
      })
    },
  },
}
</script>
