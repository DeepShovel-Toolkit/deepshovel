import React from 'react';

/**
 * 年份趋势分析的骨架屏组件
 * 在统计数据加载时显示动画效果
 */
const AnalyticsSkeleton: React.FC = () => {
  return (
    <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200 animate-pulse">
      <div className="flex items-center gap-2 mb-4">
        <div className="w-2 h-2 rounded-full bg-slate-300"></div>
        <div className="h-4 w-28 bg-slate-200 rounded"></div>
      </div>
      <div className="h-52 w-full flex items-end justify-around gap-2 px-4">
        {/* 模拟柱状图的骨架 */}
        {[40, 65, 45, 80, 55, 70, 35, 90, 60, 50].map((height, index) => (
          <div
            key={index}
            className="flex-1 bg-slate-200 rounded-t"
            style={{ 
              height: `${height}%`,
              animationDelay: `${index * 100}ms`
            }}
          ></div>
        ))}
      </div>
      {/* X轴骨架 */}
      <div className="flex justify-around mt-2 px-4">
        {Array(10).fill(0).map((_, index) => (
          <div key={index} className="h-3 w-8 bg-slate-100 rounded"></div>
        ))}
      </div>
    </div>
  );
};

export default AnalyticsSkeleton;

