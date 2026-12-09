%% STEP 01 — LOAD DATA & PROFIL SINYAL PPG (TAHAP 2)
% Input  : csvFile (raw_ppg_signal_60s_100Hz.csv)
% Output : t, x, N, Fs, Ts, dur, W + Grafik 1 (Raw PPG)
if ~exist('csvFile','var'), step00_setup; end

T   = readtable(csvFile);
t   = T.time_s;
x   = T.ppg_raw;
N   = numel(x);
Fs  = 1/mean(diff(t));
Ts  = 1/Fs;
dur = N/Fs;
W   = t <= showSec;

fprintf('\n=== STEP 01: PROFIL SINYAL ===\n');
fprintf('N = %d | Fs = %.1f Hz | Ts = %.4f s | T = %.1f s\n', N, Fs, Ts, dur);
fprintf('Max = %.4f | Min = %.4f | Mean = %.4f | Std = %.4f\n', max(x), min(x), mean(x), std(x));

figure('Name','Step 01: Raw PPG','Color','w');
plot(t, x, 'LineWidth', 0.8); grid on;
title('Grafik 1: Sinyal PPG Mentah (60 s, 100 Hz)');
xlabel('Waktu (s)'); ylabel('Amplitudo (a.u.)');
legend('PPG Raw');
