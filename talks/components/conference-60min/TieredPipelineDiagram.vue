<template>
  <svg ref="svg" class="tiered-pipeline" />
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as d3 from 'd3'
import { isDark } from '../../conference-60min/dark'

const svg = ref(null)

const W = 960, H = 340

const TIERS_DARK = [
  {
    id: 'push',
    trigger: 'every push',
    goal: 'tiered-select + run-tier 1',
    label: 'affected only',
    sub: 'changed class → 9 tests',
    badge: '< 30 s',
    color: '#4ade80',
    bg: 'rgba(20,83,45,0.88)',
  },
  {
    id: 'nightly',
    trigger: 'nightly',
    goal: 'run-tier 2',
    label: 'top-scored',
    sub: 'highest-risk ~50 %',
    badge: '~ 5 min',
    color: '#60a5fa',
    bg: 'rgba(30,58,138,0.88)',
  },
  {
    id: 'release',
    trigger: 'pre-release',
    goal: 'run-tier 3',
    label: 'full suite',
    sub: 'all deferred tests',
    badge: 'full time',
    color: '#a78bfa',
    bg: 'rgba(46,16,101,0.88)',
  },
]

const TIERS_LIGHT = [
  {
    id: 'push',
    trigger: 'every push',
    goal: 'tiered-select + run-tier 1',
    label: 'affected only',
    sub: 'changed class → 9 tests',
    badge: '< 30 s',
    color: '#15803d',
    bg: 'rgba(220,252,231,0.95)',
  },
  {
    id: 'nightly',
    trigger: 'nightly',
    goal: 'run-tier 2',
    label: 'top-scored',
    sub: 'highest-risk ~50 %',
    badge: '~ 5 min',
    color: '#1d4ed8',
    bg: 'rgba(219,234,254,0.95)',
  },
  {
    id: 'release',
    trigger: 'pre-release',
    goal: 'run-tier 3',
    label: 'full suite',
    sub: 'all deferred tests',
    badge: 'full time',
    color: '#6d28d9',
    bg: 'rgba(237,233,254,0.95)',
  },
]

const BOX_W = 240, BOX_H = 160, GAP = 60
const totalW = TIERS_DARK.length * BOX_W + (TIERS_DARK.length - 1) * GAP
const startX = (W - totalW) / 2 + BOX_W / 2
const MID_Y = H / 2 + 20

onMounted(() => {
  const dark = isDark.value
  const tiers = dark ? TIERS_DARK : TIERS_LIGHT
  const triggerColor = dark ? '#94a3b8' : '#475569'
  const goalColor    = dark ? '#64748b' : '#94a3b8'

  const root = d3.select(svg.value)
    .attr('viewBox', `0 0 ${W} ${H}`)
    .attr('width', '100%')
    .attr('preserveAspectRatio', 'xMidYMid meet')

  const defs = root.append('defs')
  const mkArr = (id, col) => defs.append('marker').attr('id', 'tp-arr-' + id)
    .attr('viewBox', '0 0 10 10').attr('refX', 9).attr('refY', 5)
    .attr('markerWidth', 6).attr('markerHeight', 6).attr('orient', 'auto')
    .append('path').attr('d', 'M0,1 L9,5 L0,9 z').attr('fill', col)
  tiers.forEach(t => mkArr(t.id, t.color))

  const shadow = defs.append('filter').attr('id', 'tp-shadow')
    .attr('x', '-15%').attr('y', '-15%').attr('width', '130%').attr('height', '130%')
  shadow.append('feDropShadow').attr('dx', 0).attr('dy', 3).attr('stdDeviation', 5)
    .attr('flood-color', 'rgba(0,0,0,0.45)')

  tiers.forEach((t, i) => {
    if (i < tiers.length - 1) {
      const x1 = startX + i * (BOX_W + GAP) + BOX_W / 2
      const x2 = startX + (i + 1) * (BOX_W + GAP) - BOX_W / 2
      root.append('line')
        .attr('x1', x1 + 4).attr('y1', MID_Y)
        .attr('x2', x2 - 6).attr('y2', MID_Y)
        .attr('stroke', tiers[i + 1].color).attr('stroke-width', 2.5)
        .attr('marker-end', `url(#tp-arr-${tiers[i + 1].id})`)
        .attr('opacity', 0.65)
    }
  })

  tiers.forEach((t, i) => {
    const cx = startX + i * (BOX_W + GAP)
    const top = MID_Y - BOX_H / 2

    const g = root.append('g')
      .attr('transform', `translate(${cx}, ${MID_Y}) scale(0)`)
      .attr('opacity', 0)

    g.transition().delay(i * 180).duration(360).ease(d3.easeBackOut.overshoot(1.3))
      .attr('transform', `translate(${cx}, ${MID_Y}) scale(1)`)
      .attr('opacity', 1)

    g.append('rect')
      .attr('x', -BOX_W / 2).attr('y', -BOX_H / 2)
      .attr('width', BOX_W).attr('height', BOX_H).attr('rx', 12)
      .attr('fill', t.bg).attr('stroke', t.color).attr('stroke-width', 2.5)
      .attr('filter', 'url(#tp-shadow)')

    g.append('rect')
      .attr('x', -BOX_W / 2 + 6).attr('y', -BOX_H / 2 + 4)
      .attr('width', BOX_W - 12).attr('height', 5).attr('rx', 2.5)
      .attr('fill', t.color).attr('opacity', 0.3)

    g.append('text').attr('y', -BOX_H / 2 - 14)
      .attr('text-anchor', 'middle').attr('font-size', 13)
      .attr('fill', triggerColor).attr('opacity', 0.85)
      .text(t.trigger)

    g.append('text').attr('y', -18)
      .attr('text-anchor', 'middle').attr('font-size', 20).attr('font-weight', 700)
      .attr('fill', t.color).text(t.label)

    g.append('text').attr('y', 10)
      .attr('text-anchor', 'middle').attr('font-size', 14).attr('opacity', 0.8)
      .attr('fill', dark ? '#cbd5e1' : '#1e293b').text(t.sub)

    const badgeW = 90, badgeH = 26
    g.append('rect')
      .attr('x', -badgeW / 2).attr('y', BOX_H / 2 - badgeH - 10)
      .attr('width', badgeW).attr('height', badgeH).attr('rx', 13)
      .attr('fill', t.color).attr('opacity', 0.18)
      .attr('stroke', t.color).attr('stroke-width', 1)

    g.append('text').attr('y', BOX_H / 2 - badgeH / 2 - 10 + 9)
      .attr('text-anchor', 'middle').attr('font-size', 13).attr('font-weight', 600)
      .attr('fill', t.color).text(t.badge)

    g.append('text').attr('y', BOX_H / 2 + 20)
      .attr('text-anchor', 'middle').attr('font-size', 11).attr('opacity', 0.5)
      .attr('fill', goalColor).text(t.goal)
  })
})
</script>

<style scoped>
.tiered-pipeline { display: block; width: 100%; max-width: 100%; }
</style>
