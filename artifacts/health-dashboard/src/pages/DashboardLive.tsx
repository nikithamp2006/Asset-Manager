import React from 'react';
import { VitalsInput } from '@/components/VitalsInput';
import { Watch3D } from '@/components/Watch3D';
import { AnalyticsPanel } from '@/components/AnalyticsPanel';

export function DashboardLive() {
  return (
    <div className="h-full grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
      {/* Left Column: Manual Controls */}
      <div className="lg:col-span-3 flex flex-col">
        <VitalsInput />
      </div>

      {/* Center Column: 3D Visualization */}
      <div className="lg:col-span-6 flex flex-col">
        <Watch3D />
      </div>

      {/* Right Column: Live Analytics */}
      <div className="lg:col-span-3 flex flex-col">
        <AnalyticsPanel />
      </div>
    </div>
  );
}
