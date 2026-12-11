<template>
  <div ref="container" class="benchmark-chart" />
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as d3 from 'd3'

const container = ref(null)

const W = 820, H = 310
const MARGIN = { top: 20, right: 100, bottom: 48, left: 190 }
const IW = W - MARGIN.left - MARGIN.right
const IH = H - MARGIN.top - MARGIN.bottom

const DATA = [
  { repo: 'commons-collections', alpha:  43.2, alpha_se: 16.8,  order:  2.2, order_se:  2.1 },
  { repo: 'commons-io',          alpha:  57.4, alpha_se:  2.1,  order: 57.5, order_se:  1.8 },
  { repo: 'guava',               alpha:  31.4, alpha_se:  8.6,  order: 12.0, order_se:  0.1 },
  { repo: 'jackson-core',        alpha:  19.5, alpha_se:  3.3,  order:  3.9, order_se:  2.1 },
  { repo: 'logbook',             alpha:   1.7, alpha_se:  0.1,  order:  1.2, order_se:  0.0 },
  { repo: 'spring-ai',           alpha:  78.8, alpha_se: 10.2,  order: 40.9, order_se:  0.5 },
]

onMounted(() => {
  const svg = d3.select(container.value)
    .append('svg')
    .attr('viewBox', `0 0 ${W} ${H}`)
    .attr('width', W).attr('height', H)
    .attr('font-family', "'Inter','Helvetica Neue',sans-serif")
    .style('font-size', '1px')

  const g = svg.append('g').attr('transform', `translate(${MARGIN.left},${MARGIN.top})`)

  const y = d3.scaleBand().domain(DATA.map(d => d.repo)).range([0, IH]).padding(0.35)
  const x = d3.scaleLinear().domain([0, 100]).range([0, IW])

  const chrome = g.append('g').attr('opacity', 0)
  chrome.transition().duration(400).attr('opacity', 1)

  ;[25, 50, 75, 100].forEach(v => {
    chrome.append('line').attr('x1', x(v)).attr('x2', x(v)).attr('y1', 0).attr('y2', IH)
      .attr('stroke', 'rgba(255,255,255,0.06)').attr('stroke-width', 1).attr('stroke-dasharray', '2,3')
  })

  // x-axis
  const axisG = chrome.append('g').attr('transform', `translate(0,${IH + 6})`)
  ;[0, 25, 50, 75, 100].forEach(v => {
    axisG.append('text').attr('x', x(v)).attr('y', 16)
      .attr('text-anchor', 'middle').style('font-size', '14px').attr('fill', '#64748b').text(`${v}%`)
  })
  axisG.append('text').attr('x', IW / 2).attr('y', 36)
    .attr('text-anchor', 'middle').style('font-size', '13px').attr('fill', '#64748b')
    .text('% of suite time elapsed when first failure surfaces')

  // Legend
  const leg = chrome.append('g').attr('transform', `translate(${IW + 14}, 6)`)
  ;[
    { col: 'rgba(239,68,68,0.5)', label: 'Alphabetical' },
    { col: '#4ade80',             label: 'test-order'   },
  ].forEach((item, i) => {
    leg.append('rect').attr('x', 0).attr('y', i * 24).attr('width', 14).attr('height', 12).attr('rx', 2).attr('fill', item.col)
    leg.append('text').attr('x', 20).attr('y', i * 24 + 11).style('font-size', '14px').attr('fill', '#94a3b8').text(item.label)
  })
  leg.append('line').attr('x1', 3).attr('x2', 11).attr('y1', 58).attr('y2', 58)
    .attr('stroke', 'rgba(255,255,255,0.35)').attr('stroke-width', 1.5)
  leg.append('text').attr('x', 20).attr('y', 62).style('font-size', '13px').attr('fill', '#64748b').text('± std err')

  // Bars
  DATA.forEach((d, ri) => {
    const rowDelay = 200 + ri * 130
    const yPos = y(d.repo)
    const bH   = y.bandwidth()
    const topH = bH * 0.42
    const botH = bH * 0.42
    const gap  = bH * 0.16

    // Repo label
    g.append('text').attr('x', -10).attr('y', yPos + bH / 2 + 5)
      .attr('text-anchor', 'end').style('font-size', '15px').attr('font-weight', 500)
      .attr('fill', '#94a3b8').attr('opacity', 0)
      .transition().delay(rowDelay).duration(250).attr('opacity', 1)
      .selection().text(d.repo)

    // Alpha bar
    g.append('rect').attr('x', 0).attr('y', yPos).attr('height', topH).attr('rx', 3)
      .attr('fill', 'rgba(239,68,68,0.22)').attr('stroke', 'rgba(239,68,68,0.5)').attr('stroke-width', 1)
      .attr('width', 0)
      .transition().delay(rowDelay).duration(380).ease(d3.easeCubicOut)
      .attr('width', x(d.alpha))

    // Alpha error bar
    const alphaErrG = g.append('g').attr('opacity', 0)
    alphaErrG.transition().delay(rowDelay + 430).duration(200).attr('opacity', 1)
    const aMid = yPos + topH / 2
    alphaErrG.append('line')
      .attr('x1', x(d.alpha - d.alpha_se)).attr('x2', x(d.alpha + d.alpha_se))
      .attr('y1', aMid).attr('y2', aMid)
      .attr('stroke', 'rgba(239,68,68,0.8)').attr('stroke-width', 1.5)
    ;[-1, 1].forEach(dir => {
      alphaErrG.append('line')
        .attr('x1', x(d.alpha + dir * d.alpha_se)).attr('x2', x(d.alpha + dir * d.alpha_se))
        .attr('y1', aMid - 4).attr('y2', aMid + 4)
        .attr('stroke', 'rgba(239,68,68,0.8)').attr('stroke-width', 1.5)
    })

    // Order bar
    g.append('rect')
      .attr('x', 0).attr('y', yPos + topH + gap).attr('height', botH).attr('rx', 3)
      .attr('fill', 'rgba(74,222,128,0.18)').attr('stroke', 'rgba(74,222,128,0.6)').attr('stroke-width', 1)
      .attr('width', 0)
      .transition().delay(rowDelay + 150).duration(520).ease(d3.easeCubicOut)
      .attr('width', x(d.order))

    // Order error bar
    const orderErrG = g.append('g').attr('opacity', 0)
    orderErrG.transition().delay(rowDelay + 720).duration(200).attr('opacity', 1)
    const oMid = yPos + topH + gap + botH / 2
    orderErrG.append('line')
      .attr('x1', x(Math.max(0, d.order - d.order_se))).attr('x2', x(d.order + d.order_se))
      .attr('y1', oMid).attr('y2', oMid)
      .attr('stroke', 'rgba(74,222,128,0.8)').attr('stroke-width', 1.5)
    ;[-1, 1].forEach(dir => {
      const xv = d.order + dir * d.order_se
      if (xv < 0) return
      orderErrG.append('line')
        .attr('x1', x(xv)).attr('x2', x(xv))
        .attr('y1', oMid - 4).attr('y2', oMid + 4)
        .attr('stroke', 'rgba(74,222,128,0.8)').attr('stroke-width', 1.5)
    })

    // Dot at tip of green bar
    g.append('circle').attr('cx', x(d.order)).attr('cy', oMid)
      .attr('r', 0).attr('fill', '#4ade80')
      .transition().delay(rowDelay + 700).duration(200).ease(d3.easeBackOut.overshoot(2))
      .attr('r', 4)

  })
})
</script>

<style scoped>
.benchmark-chart { display: block; width: 100%; }
</style>
