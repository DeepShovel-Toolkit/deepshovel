import React from 'react';

/**
 * 关键词词云的骨架屏组件
 * 在关键词数据加载时显示动画效果
 */
const KeywordCloudSkeleton: React.FC = () => {
  // 模拟不同大小的关键词标签
  const skeletonSizes = [
    'w-16', 'w-24', 'w-12', 'w-20', 'w-14', 
    'w-28', 'w-10', 'w-18', 'w-22', 'w-16',
    'w-20', 'w-12', 'w-24', 'w-14', 'w-18'
  ];

  return (
    <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200 animate-pulse">
      {/* 标题骨架 */}
      <div className="flex items-center gap-2 mb-4">
        <div className="w-2 h-2 rounded-full bg-slate-300"></div>
        <div className="h-4 w-24 bg-slate-200 rounded"></div>
      </div>
      
      {/* 关键词标签骨架 */}
      <div className="flex flex-wrap gap-2 justify-center items-center min-h-[120px]">
        {skeletonSizes.map((width, index) => (
          <div
            key={index}
            className={`h-6 ${width} bg-slate-200 rounded-full`}
            style={{ 
              animationDelay: `${index * 50}ms`,
              opacity: 0.5 + Math.random() * 0.5
            }}
          ></div>
        ))}
      </div>
      
      {/* 图例骨架 */}
      <div className="mt-4 pt-3 border-t border-slate-100">
        <div className="flex items-center justify-center gap-4">
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded bg-slate-200"></div>
            <div className="h-3 w-10 bg-slate-100 rounded"></div>
          </div>
          <div className="w-20 h-2 bg-gradient-to-r from-slate-200 to-slate-300 rounded"></div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded bg-slate-300"></div>
            <div className="h-3 w-10 bg-slate-100 rounded"></div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default KeywordCloudSkeleton;

