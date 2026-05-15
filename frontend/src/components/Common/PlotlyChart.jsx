import { useRef, useEffect } from 'react'
import Plotly from 'plotly.js/dist/plotly.min.js'

export default function PlotlyChart({ data, layout, config, style }) {
  const el = useRef(null)

  useEffect(() => {
    if (!el.current) return
    Plotly.react(el.current, data ?? [], layout ?? {}, config ?? {})
  }, [data, layout, config])

  useEffect(() => {
    const node = el.current
    return () => { if (node) Plotly.purge(node) }
  }, [])

  return <div ref={el} style={style} />
}
