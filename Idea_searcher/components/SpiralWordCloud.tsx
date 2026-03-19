import React, { useEffect, useRef, useMemo, useState } from 'react';
import * as d3 from 'd3';
import cloud from 'd3-cloud';
import { KeywordDistribution } from '../types';
import { cleanKeyword } from '../utils/highlightText';

interface SpiralWordCloudProps {
  keywords: KeywordDistribution[];
  maxKeywords?: number;
  width?: number;
  height?: number;
}

interface WordData {
  text: string;
  size: number;
  count: number;
  x?: number;
  y?: number;
  rotate?: number;
}

const SpiralWordCloud: React.FC<SpiralWordCloudProps> = ({
  keywords,
  maxKeywords = 30,
  width = 300,
  height = 280, // 增加高度以容纳更多词
}) => {
  const svgRef = useRef<SVGSVGElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const tooltipRef = useRef<HTMLDivElement>(null);
  const zoomRef = useRef<d3.ZoomBehavior<SVGSVGElement, unknown> | null>(null);
  const [dimensions, setDimensions] = useState({ width, height });
  const [words, setWords] = useState<WordData[]>([]);
  const [zoomLevel, setZoomLevel] = useState(1);
  const [displayedCount, setDisplayedCount] = useState(0);

  // 处理关键词数据
  const processedKeywords = useMemo(() => {
    if (!keywords || keywords.length === 0) return [];
    
    const topKeywords = keywords.slice(0, maxKeywords);
    const counts = topKeywords.map(k => k.count);
    const maxCount = Math.max(...counts);
    const minCount = Math.min(...counts);
    const range = maxCount - minCount || 1;
    
    // 计算字体大小（10-28px，减小范围以容纳更多词）
    return topKeywords.map(k => ({
      text: cleanKeyword(k.keyword), // 清理关键词（去除单引号等）
      count: k.count,
      // 使用平方根缩放，让小词更可见
      size: 10 + Math.sqrt((k.count - minCount) / range) * 18,
    }));
  }, [keywords, maxKeywords]);

  // 颜色比例尺
  const colorScale = useMemo(() => {
    if (processedKeywords.length === 0) return () => '#f59e0b';
    
    const counts = processedKeywords.map(k => k.count);
    const maxCount = Math.max(...counts);
    const minCount = Math.min(...counts);
    
    return d3.scaleLinear<string>()
      .domain([minCount, maxCount])
      .range(['#fcd34d', '#b45309']) // 从浅琥珀色到深琥珀色
      .interpolate(d3.interpolateHcl);
  }, [processedKeywords]);

  // 监听容器大小变化
  useEffect(() => {
    if (!containerRef.current) return;
    
    const resizeObserver = new ResizeObserver(entries => {
      for (const entry of entries) {
        const { width: w } = entry.contentRect;
        if (w > 0) {
          // 增加高度以容纳更多关键词
          setDimensions({ width: w, height: Math.max(260, w * 0.85) });
        }
      }
    });
    
    resizeObserver.observe(containerRef.current);
    return () => resizeObserver.disconnect();
  }, []);

  // 生成词云布局
  useEffect(() => {
    if (processedKeywords.length === 0 || dimensions.width === 0) return;

    const layout = cloud<WordData>()
      .size([dimensions.width, dimensions.height])
      .words(processedKeywords.map(d => ({ ...d })))
      .padding(3) // 减小 padding 以容纳更多词
      .rotate(() => 0) // 所有文字都横着
      .font('Inter, system-ui, sans-serif')
      .fontSize(d => d.size || 10)
      .spiral('archimedean')
      .random(() => 0.5) // 固定随机种子，使布局更稳定
      .on('end', (computedWords) => {
        setWords(computedWords as WordData[]);
        setDisplayedCount(computedWords.length);
      });

    layout.start();
  }, [processedKeywords, dimensions]);

  // 计算初始居中的 transform
  const initialTransform = useMemo(() => {
    return d3.zoomIdentity.translate(dimensions.width / 2, dimensions.height / 2);
  }, [dimensions]);

  // 渲染词云和缩放功能
  useEffect(() => {
    if (!svgRef.current || words.length === 0) return;

    const svg = d3.select(svgRef.current);
    
    // 清除之前的内容
    svg.selectAll('*').remove();

    // 创建主容器组
    const g = svg.append('g')
      .attr('class', 'wordcloud-container');

    // 创建缩放行为
    const zoom = d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.5, 3])
      .on('zoom', (event) => {
        g.attr('transform', event.transform.toString());
        setZoomLevel(event.transform.k);
      });

    zoomRef.current = zoom;

    // 应用缩放到 SVG
    svg.call(zoom);

    // 设置初始 transform（居中）
    svg.call(zoom.transform, initialTransform);

    // 双击重置缩放到居中位置
    svg.on('dblclick.zoom', () => {
      svg.transition()
        .duration(300)
        .call(zoom.transform, initialTransform);
      setZoomLevel(1);
    });

    // 渲染文字（相对于容器组的原点，通过 zoom transform 居中）
    const text = g.selectAll('text')
      .data(words)
      .enter()
      .append('text')
      .style('font-size', d => `${d.size}px`)
      .style('font-family', 'Inter, system-ui, sans-serif')
      .style('font-weight', d => (d.size || 10) > 20 ? '600' : '400')
      .style('fill', d => colorScale(d.count))
      .style('cursor', 'default')
      .style('user-select', 'none')
      .attr('text-anchor', 'middle')
      .attr('dominant-baseline', 'middle')
      .attr('x', d => d.x || 0)
      .attr('y', d => d.y || 0)
      .text(d => d.text)
      .style('opacity', 0);

    // 入场动画
    text.transition()
      .duration(600)
      .delay((_, i) => i * 15)
      .style('opacity', 1);

    // 显示 tooltip 的函数
    const showTooltip = (event: MouseEvent, text: string, count: number) => {
      if (!tooltipRef.current) return;
      const tooltip = tooltipRef.current;
      tooltip.innerHTML = `<strong>${text}</strong>: ${count} papers`;
      tooltip.style.opacity = '1';
      tooltip.style.left = `${event.clientX + 12}px`;
      tooltip.style.top = `${event.clientY - 32}px`;
    };

    // 隐藏 tooltip 的函数
    const hideTooltip = () => {
      if (!tooltipRef.current) return;
      tooltipRef.current.style.opacity = '0';
    };

    // 悬停效果
    text
      .on('mouseenter', function(event: MouseEvent, d) {
        d3.select(this)
          .transition()
          .duration(150)
          .style('font-size', `${(d.size || 10) * 1.15}px`)
          .style('fill', '#1e293b')
          .style('font-weight', '700');
        
        showTooltip(event, d.text, d.count);
      })
      .on('mousemove', function(event: MouseEvent, d) {
        // 让 tooltip 跟随鼠标移动
        if (!tooltipRef.current) return;
        tooltipRef.current.style.left = `${event.clientX + 12}px`;
        tooltipRef.current.style.top = `${event.clientY - 32}px`;
      })
      .on('mouseleave', function(_, d) {
        d3.select(this)
          .transition()
          .duration(150)
          .style('font-size', `${d.size}px`)
          .style('fill', colorScale(d.count))
          .style('font-weight', (d.size || 10) > 20 ? '600' : '400');
        
        hideTooltip();
      });

  }, [words, dimensions, colorScale, initialTransform]);

  if (!keywords || keywords.length === 0) {
    return (
      <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
        <div className="flex items-center gap-2 mb-3">
          <span className="w-2 h-2 rounded-full bg-amber-500"></span>
          <h3 className="text-sm font-semibold text-slate-700">Keyword Cloud</h3>
        </div>
        <div className="text-sm text-slate-400 text-center py-8">
          No keywords available
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
      {/* Tooltip */}
      <div
        ref={tooltipRef}
        className="fixed pointer-events-none bg-slate-800 text-white text-xs px-2.5 py-1.5 rounded-lg shadow-lg z-[9999] opacity-0 transition-opacity duration-150"
        style={{ transform: 'translateY(-50%)' }}
      />
      
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-amber-500"></span>
          <h3 className="text-sm font-semibold text-slate-700">Keyword Cloud</h3>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400">
            {displayedCount}/{Math.min(keywords.length, maxKeywords)} shown
          </span>
          {zoomLevel !== 1 && (
            <button
              onClick={() => {
                if (svgRef.current && zoomRef.current) {
                  const svg = d3.select(svgRef.current);
                  svg.transition()
                    .duration(300)
                    .call(zoomRef.current.transform, initialTransform);
                  setZoomLevel(1);
                }
              }}
              className="text-xs text-amber-600 font-medium hover:text-amber-800 transition-colors"
            >
              {Math.round(zoomLevel * 100)}% ↺
            </button>
          )}
        </div>
      </div>
      
      {/* 操作提示 */}
      <div className="text-xs text-slate-400 mb-2 text-center">
        🖱️ Scroll to zoom • Double-click to reset
      </div>
      
      {/* Word Cloud Container */}
      <div 
        ref={containerRef}
        className="relative overflow-hidden rounded-lg bg-gradient-to-br from-amber-50/50 to-orange-50/50 border border-amber-100"
        style={{ minHeight: dimensions.height }}
      >
        <svg
          ref={svgRef}
          width={dimensions.width}
          height={dimensions.height}
          style={{ display: 'block', cursor: 'grab' }}
        />
      </div>
      
      {/* Legend */}
      <div className="mt-3 flex items-center justify-center gap-3 text-xs text-slate-500">
        <div className="flex items-center gap-1">
          <span className="w-3 h-3 rounded" style={{ backgroundColor: '#fcd34d' }}></span>
          <span>Less frequent</span>
        </div>
        <div className="w-12 h-2 rounded" style={{ 
          background: 'linear-gradient(to right, #fcd34d, #b45309)' 
        }}></div>
        <div className="flex items-center gap-1">
          <span className="w-3 h-3 rounded" style={{ backgroundColor: '#b45309' }}></span>
          <span>More frequent</span>
        </div>
      </div>
    </div>
  );
};

export default SpiralWordCloud;

