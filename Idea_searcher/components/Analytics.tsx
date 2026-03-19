import React from 'react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer 
} from 'recharts';
import { SearchStats } from '../types';

interface AnalyticsProps {
  stats: SearchStats;
}

const Analytics: React.FC<AnalyticsProps> = ({ stats }) => {
  return (
    <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200">
      <h3 className="text-sm font-semibold text-slate-700 mb-4 flex items-center gap-2">
        <span className="w-2 h-2 rounded-full bg-amber-500"></span>
        Publication Trend
      </h3>
      <div className="h-52 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart 
            data={stats.yearDistribution}
            margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
          >
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
            <XAxis 
              dataKey="year" 
              tick={{fontSize: 10, fill: '#64748b'}} 
              axisLine={false}
              tickLine={false}
              dy={10}
            />
            <YAxis 
              tick={{fontSize: 10, fill: '#64748b'}} 
              axisLine={false}
              tickLine={false}
              allowDecimals={false}
            />
            <Tooltip 
              cursor={{fill: '#f8fafc'}}
              contentStyle={{ 
                borderRadius: '8px', 
                border: '1px solid #e2e8f0', 
                boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                fontSize: '12px',
                color: '#1e293b'
              }}
            />
            <Bar 
              dataKey="count" 
              fill="#334155" 
              radius={[4, 4, 0, 0]} 
              barSize={24}
              name="Papers"
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default Analytics;