%% STEP 00 — SETUP PARAMETER & FUNGSI BANTU
% Jalankan file ini PERTAMA KALI sebelum menjalankan step01..step07
% (atau jalankan run_all_steps.m untuk menjalankan semua berurutan).
clear; clc; close all;

% --- Parameter Utama (ubah di sini saat demo) ---
csvFile        = 'raw_ppg_signal_60s_100Hz.csv';
if ~exist(csvFile, 'file') && exist(fullfile('..','..',csvFile), 'file')
    csvFile = fullfile('..','..',csvFile);
elseif ~exist(csvFile, 'file') && exist(fullfile('..',csvFile), 'file')
    csvFile = fullfile('..',csvFile);
end

fLow           = 0.5;                % cutoff bawah (Hz) = 30 BPM
fHigh          = 4.0;                % cutoff atas  (Hz) = 240 BPM
filtOrder      = 4;                  % orde Butterworth
noiseLevels    = [0.02 0.1 0.3];     % 3 level Gaussian noise
promFrac       = 0.30;               % prominence 30% rentang amplitudo
maxBPM         = 220;                % batas atas BPM -> dasar MinPeakDistance
minBPM         = 40;                 % batas bawah BPM valid
showSec        = 10;                 % potongan waktu grafik (detik)
rng(42);

haveToolbox = exist('butter','file') > 0 && exist('filtfilt','file') > 0 ...
              && exist('findpeaks','file') > 0;
fprintf('Setup selesai. CSV: %s | Signal Processing Toolbox: %d\n', csvFile, haveToolbox);
