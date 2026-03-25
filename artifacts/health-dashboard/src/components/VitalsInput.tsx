import React from 'react';
import { useVitals } from '@/context/VitalsContext';
import { Heart, Activity, Thermometer, Footprints, Settings2, Zap } from 'lucide-react';

export function VitalsInput() {
  const { vitals, updateVital, watchColors, setWatchColors } = useVitals();

  return (
    <div className="glass-panel rounded-3xl p-6 flex flex-col gap-6 h-full">
      <div>
        <h2 className="text-2xl font-bold flex items-center gap-2 mb-1">
          <Settings2 className="text-primary" />
          Manual Vitals
        </h2>
        <p className="text-sm text-muted-foreground">Adjust sliders to simulate sensor readings</p>
      </div>

      <div className="space-y-6">
        {/* BVP */}
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <label className="text-sm font-semibold flex items-center gap-2">
              <Heart className="w-4 h-4 text-red-500" />
              Heart Rate (BVP)
            </label>
            <span className="font-mono font-bold text-lg">{vitals.bvp} <span className="text-xs text-muted-foreground">bpm</span></span>
          </div>
          <input 
            type="range" 
            min="30" max="200" 
            value={vitals.bvp} 
            onChange={(e) => updateVital('bvp', parseInt(e.target.value))}
            className="w-full accent-red-500"
          />
          <div className="flex justify-between text-[10px] text-muted-foreground uppercase font-bold tracking-wider">
            <span>Bradycardia</span>
            <span>Normal</span>
            <span>Tachycardia</span>
          </div>
        </div>

        {/* EDA */}
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <label className="text-sm font-semibold flex items-center gap-2">
              <Activity className="w-4 h-4 text-cyan-500" />
              Stress (EDA)
            </label>
            <span className="font-mono font-bold text-lg">{vitals.eda.toFixed(1)} <span className="text-xs text-muted-foreground">µS</span></span>
          </div>
          <input 
            type="range" 
            min="0" max="20" step="0.1"
            value={vitals.eda} 
            onChange={(e) => updateVital('eda', parseFloat(e.target.value))}
            className="w-full accent-cyan-500"
          />
           <div className="flex justify-between text-[10px] text-muted-foreground uppercase font-bold tracking-wider">
            <span>Calm</span>
            <span>Active</span>
            <span>High Stress</span>
          </div>
        </div>

        {/* Temp */}
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <label className="text-sm font-semibold flex items-center gap-2">
              <Thermometer className="w-4 h-4 text-orange-500" />
              Temperature
            </label>
            <span className="font-mono font-bold text-lg">{vitals.temp.toFixed(1)} <span className="text-xs text-muted-foreground">°C</span></span>
          </div>
          <input 
            type="range" 
            min="35" max="42" step="0.1"
            value={vitals.temp} 
            onChange={(e) => updateVital('temp', parseFloat(e.target.value))}
            className="w-full accent-orange-500"
          />
           <div className="flex justify-between text-[10px] text-muted-foreground uppercase font-bold tracking-wider">
            <span>Hypo</span>
            <span>Normal</span>
            <span>Fever</span>
          </div>
        </div>

        {/* Accelerometer */}
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <label className="text-sm font-semibold flex items-center gap-2">
              <Zap className="w-4 h-4 text-purple-500" />
              Accelerometer
            </label>
            <span className="font-mono font-bold text-lg">{typeof vitals.accel === 'number' ? vitals.accel.toFixed(1) : '0.0'} <span className="text-xs text-muted-foreground">g</span></span>
          </div>
          <input
            type="range"
            min="0" max="10" step="0.1"
            value={typeof vitals.accel === 'number' ? vitals.accel : 0}
            onChange={(e) => updateVital('accel', parseFloat(e.target.value))}
            className="w-full accent-purple-500"
          />
          <div className="flex justify-between text-[10px] text-muted-foreground uppercase font-bold tracking-wider">
            <span>Still</span>
            <span>Active</span>
            <span>Intense</span>
          </div>
        </div>

        {/* Activity */}
        <div className="space-y-2">
          <label className="text-sm font-semibold flex items-center gap-2">
            <Footprints className="w-4 h-4 text-purple-500" />
            Activity Level
          </label>
          <select 
            value={vitals.activity}
            onChange={(e) => updateVital('activity', e.target.value)}
            className="w-full bg-background border border-border rounded-xl p-3 text-sm focus:ring-2 focus:ring-primary outline-none transition-all cursor-pointer font-medium"
          >
            <option value="sleeping">Sleeping</option>
            <option value="resting">Resting / Sitting</option>
            <option value="working">Working / Stressed</option>
            <option value="walking">Walking</option>
            <option value="running">Running / Exercising</option>
          </select>
        </div>
      </div>

      <div className="mt-auto pt-6 border-t border-border">
        <h3 className="text-sm font-semibold mb-3">Watch Customization</h3>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-xs text-muted-foreground block mb-2">Strap Color</label>
            <div className="flex gap-2">
              {['#0ea5e9', '#ef4444', '#10b981', '#f97316', '#a855f7'].map(c => (
                <button
                  key={c}
                  onClick={() => setWatchColors(p => ({...p, strap: c}))}
                  className={`w-6 h-6 rounded-full border-2 transition-transform hover:scale-110 ${watchColors.strap === c ? 'border-foreground' : 'border-transparent'}`}
                  style={{ backgroundColor: c }}
                  aria-label={`Select color ${c}`}
                />
              ))}
            </div>
          </div>
          <div>
             <label className="text-xs text-muted-foreground block mb-2">Body Color</label>
            <div className="flex gap-2">
              {['#1e293b', '#e2e8f0', '#b45309', '#0f172a'].map(c => (
                <button
                  key={c}
                  onClick={() => setWatchColors(p => ({...p, body: c}))}
                  className={`w-6 h-6 rounded-full border-2 transition-transform hover:scale-110 ${watchColors.body === c ? 'border-foreground' : 'border-transparent'}`}
                  style={{ backgroundColor: c }}
                  aria-label={`Select body color ${c}`}
                />
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
