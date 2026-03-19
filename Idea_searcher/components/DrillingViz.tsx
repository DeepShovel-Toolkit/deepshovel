import React, { useMemo } from 'react';
import { SearchStats } from '../types';

interface DrillingVizProps {
  stats: SearchStats;
}

const DrillingViz: React.FC<DrillingVizProps> = ({ stats }) => {
  const maturity = stats.topicMaturity || 55; 
  const displayDepth = (maturity / 100) * 5000; // Simulated depth in meters
  
  // Sort years: Newest on top (Surface), Oldest at bottom (Deep)
  const sortedYears = useMemo(() => {
    return [...stats.yearDistribution].sort((a, b) => b.year - a.year);
  }, [stats.yearDistribution]);

  const totalPapers = stats.totalPapers || 1;

  return (
    <div className="relative bg-[#0b1121] rounded-lg overflow-hidden font-mono text-xs select-none">
      {/* SVG Patterns Definitions */}
      <svg className="absolute w-0 h-0">
        <defs>
          {/* Sandstone Pattern (Dots) */}
          <pattern id="sandstone" x="0" y="0" width="20" height="20" patternUnits="userSpaceOnUse">
             <rect width="20" height="20" fill="#2d2a26" />
             <circle cx="2" cy="2" r="1" fill="#78716c" opacity="0.5"/>
             <circle cx="12" cy="12" r="1" fill="#78716c" opacity="0.5"/>
             <circle cx="18" cy="5" r="1" fill="#78716c" opacity="0.5"/>
          </pattern>
          {/* Shale Pattern (Dashes) */}
          <pattern id="shale" x="0" y="0" width="10" height="10" patternUnits="userSpaceOnUse">
            <rect width="10" height="10" fill="#1e293b" />
            <line x1="0" y1="5" x2="10" y2="5" stroke="#475569" strokeWidth="1" />
          </pattern>
          {/* Limestone (Blocks) */}
          <pattern id="limestone" x="0" y="0" width="20" height="10" patternUnits="userSpaceOnUse">
            <rect width="20" height="10" fill="#334155" />
            <rect x="0" y="0" width="19" height="9" fill="none" stroke="#64748b" strokeWidth="0.5" />
          </pattern>
        </defs>
      </svg>

      {/* Header Info */}
      <div className="p-3 border-b border-slate-800 flex justify-between items-center bg-slate-900/80 backdrop-blur-sm z-10 relative">
        <div className="flex flex-col">
           <span className="text-slate-500 font-bold tracking-widest text-[10px]">WELL MONITOR</span>
           <span className="text-amber-500 font-bold">TOPIC MATURITY</span>
        </div>
        <div className="text-right">
           <span className="block text-slate-400">ROP: 15.2 m/hr</span>
           <span className="block text-white font-bold">{maturity.toFixed(1)}% TD</span>
        </div>
      </div>

      <div className="flex h-[450px] relative">
        
        {/* Track 1: Depth Ruler */}
        <div className="w-10 flex-none border-r border-slate-700 bg-[#0f172a] text-slate-500 flex flex-col justify-between py-2 text-[9px] text-right pr-1">
          {[0, 1000, 2000, 3000, 4000, 5000].map(d => (
            <div key={d} className="relative h-px w-full bg-transparent">
              <span className="absolute right-0 -top-1.5">{d}m</span>
              <div className="absolute right-[-4px] top-0 w-1 h-px bg-slate-600"></div>
            </div>
          ))}
        </div>

        {/* Track 2: The Wellbore (Animation) */}
        <div className="w-16 flex-none relative bg-[#020617] border-r border-slate-800 flex justify-center overflow-hidden">
           {/* Casing Pipe */}
           <div className="absolute top-0 w-8 h-full border-x-2 border-slate-600 bg-slate-800/30"></div>
           
           {/* Drill String */}
           <div 
              className="w-1.5 bg-gradient-to-b from-slate-300 to-slate-500 absolute top-0 z-10 transition-all duration-1000 ease-out"
              style={{ height: `${maturity}%` }}
           >
              {/* Spinning Bit */}
              <div className="absolute -bottom-3 -left-[5px] w-4 h-5 animate-spin">
                 <svg viewBox="0 0 20 20" fill="#f59e0b">
                    <path d="M10 0L13 3L10 6L7 3L10 0Z" />
                    <rect x="7" y="3" width="6" height="12" rx="1" />
                    <path d="M7 15L10 18L13 15" />
                 </svg>
              </div>
           </div>

           {/* Mud/Fluid animation hints */}
           <div className="absolute inset-0 w-full h-full opacity-20 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAiIGhlaWdodD0iMjAiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PGNpcmNsZSBjeD0iMiIgY3k9IjIiIHI9IjEiIGZpbGw9IiZmZmZmZmYiLz48L3N2Zz4=')] animate-pulse"></div>
        </div>

        {/* Track 3: Lithology / Research Strata */}
        <div className="flex-1 relative flex flex-col w-full h-full">
          {sortedYears.map((item, idx) => {
             // Calculate height based on paper count, ensure min height
             const relativeHeight = Math.max((item.count / totalPapers) * 100, 8); // Min 8% height per block
             
             // Assign a "Lithology" based on some hash of the year (just for consistent visual variety)
             const lithologyType = item.year % 3 === 0 ? 'url(#sandstone)' : item.year % 2 === 0 ? 'url(#limestone)' : 'url(#shale)';
             
             return (
               <div 
                key={item.year} 
                className="w-full border-b border-black/50 relative group transition-all hover:brightness-125"
                style={{ 
                  height: `${relativeHeight}%`,
                  background: lithologyType
                }}
               >
                  {/* Research Year Label */}
                  <div className="absolute left-2 top-1/2 -translate-y-1/2 bg-black/60 px-1.5 py-0.5 rounded text-white font-bold text-[10px] border border-white/10">
                    {item.year}
                  </div>

                  {/* Volume Bar (Gamma Ray Log Style) */}
                  <div className="absolute right-0 top-0 bottom-0 bg-amber-500/20" style={{ width: `${(item.count / totalPapers) * 100}%` }}>
                     <div className="absolute right-0 top-0 bottom-0 w-px bg-amber-500/50"></div>
                  </div>

                  {/* Tooltip */}
                  <div className="opacity-0 group-hover:opacity-100 absolute right-2 top-1/2 -translate-y-1/2 z-20 bg-slate-800 text-white px-2 py-1 rounded shadow-lg border border-slate-600 text-[10px] whitespace-nowrap">
                     {item.count} Studies ({item.count > 5 ? 'High Porosity' : 'Low Perm'})
                  </div>
               </div>
             );
          })}
          
          {/* Unexplored Depths */}
          <div className="flex-1 bg-slate-900 flex items-center justify-center opacity-50 relative overflow-hidden">
             <div className="text-slate-700 font-bold rotate-90 whitespace-nowrap">UNEXPLORED FORMATION</div>
          </div>
        </div>
      </div>

      {/* Footer / Legend */}
      <div className="bg-slate-950 p-2 flex gap-4 border-t border-slate-800 text-[9px] text-slate-400 justify-center">
         <div className="flex items-center gap-1">
            <div className="w-3 h-3 bg-[#2d2a26] border border-slate-600"></div> Sandstone
         </div>
         <div className="flex items-center gap-1">
            <div className="w-3 h-3 bg-[#1e293b] border border-slate-600"></div> Shale
         </div>
         <div className="flex items-center gap-1">
            <div className="w-3 h-3 bg-[#334155] border border-slate-600"></div> Carbonate
         </div>
      </div>
    </div>
  );
};

export default DrillingViz;