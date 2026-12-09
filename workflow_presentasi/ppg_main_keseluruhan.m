%% =====================================================================
%  PROYEK DETEKSI DENYUT JANTUNG (HEART RATE) DARI SINYAL PPG
%  Program MATLAB terintegrasi (Tahap 2 - 15)
%  Mata kuliah : Sinyal & Sistem
%
%  CARA PAKAI (MATLAB Online):
%   1) Upload file ini + raw_ppg_signal_60s_100Hz.csv ke folder yang SAMA
%   2) Klik Run (atau jalankan per bagian: Ctrl+Enter pada tiap section)
%   3) Semua grafik muncul + tersimpan di folder "figures_matlab"
%
%  Fungsi toolbox yang dipakai: butter, filtfilt, findpeaks
%  (bila Signal Processing Toolbox tidak ada, program otomatis memakai
%   cadangan sederhana -> lihat bagian fungsi di akhir file)
%% =====================================================================
clear; clc; close all;

%% ---------------------------------------------------------------------
%  0. PARAMETER (ubah di sini saat demo / diminta dosen)
% ---------------------------------------------------------------------
csvFile      = 'raw_ppg_signal_60s_100Hz.csv';
if ~exist(csvFile, 'file') && exist(fullfile('..', csvFile), 'file')
    csvFile = fullfile('..', csvFile);
end
fLow         = 0.5;          % batas bawah bandpass (Hz)   -> 30 BPM
fHigh        = 4.0;          % batas atas  bandpass (Hz)   -> 240 BPM
filtOrder    = 4;            % orde Butterworth (bandpass jadi orde 8)
noiseLevels  = [0.02 0.1 0.3];   % rendah, sedang, tinggi
promFrac     = 0.3;          % MinPeakProminence = 30% dari rentang amplitudo
promFracUnf  = 0.1;          % dipakai utk sinyal TANPA filter (pembanding)
maxBPM       = 220;          % dasar MinPeakDistance
minBPM       = 40;           % batas bawah IBI valid
minDistSamples = [];         % MinPeakDistance manual (sampel). [] = otomatis floor(Fs*60/maxBPM)
winSec       = 10;           % lebar jendela moving-window HR (detik)
showSec      = 10;           % lama potongan sinyal yang digambar (detik)

% --- Khusus skenario ubah Fs (lihat README_Presentasi.md, Skenario 1) ---
dsFactor     = 1;            % 1 = normal (100 Hz) | 2 -> 50 Hz | 4 -> 25 Hz | 10 -> 10 Hz
FsOverride   = [];           % [] = normal | 50 atau 200 = simulasi SALAH menulis Fs
rng(42);                     % supaya noise acak bisa diulang

outDir = 'figures_matlab';
if ~exist(outDir, 'dir'), mkdir(outDir); end

haveToolbox = exist('butter','file') > 0 && exist('filtfilt','file') > 0 ...
              && exist('findpeaks','file') > 0;
if haveToolbox
    disp('Signal Processing Toolbox: TERSEDIA (butter/filtfilt/findpeaks dipakai)');
else
    disp('Signal Processing Toolbox: TIDAK ada -> memakai fungsi cadangan');
end

%% ---------------------------------------------------------------------
%  TAHAP 2. MEMBACA & MEREPRESENTASIKAN SINYAL
% ---------------------------------------------------------------------
T  = readtable(csvFile);
t  = T.time_s;                 % vektor waktu (detik)
x  = T.ppg_raw;                % sinyal PPG mentah
N  = numel(x);                 % jumlah sampel
Fs = 1/mean(diff(t));          % frekuensi sampling (Hz)
Ts = 1/Fs;                     % periode sampling (s)
dur = N/Fs;                    % durasi (s)

% --- Skenario Fs: downsample benar (anti-aliasing) ---
if dsFactor > 1
    if exist('resample','file')
        x = resample(x, 1, dsFactor);          % filter anti-aliasing otomatis
    else
        x = movmean(x, dsFactor);              % cadangan: rata-rata lalu ambil tiap-n
        x = x(1:dsFactor:end);
    end
    t  = t(1:dsFactor:numel(t));
    t  = t(1:numel(x));
    N  = numel(x);
    Fs = 1/mean(diff(t));
    Ts = 1/Fs;  dur = N/Fs;
end
% --- Skenario Fs: salah menulis Fs (data TIDAK diubah, hanya angka Fs) ---
if ~isempty(FsOverride)
    Fs = FsOverride;  Ts = 1/Fs;  dur = N/Fs;
    fprintf('PERINGATAN: Fs dipaksa = %g Hz (bukan Fs asli data)\n', Fs);
end
% --- Jaga batas Nyquist: fHigh harus < Fs/2 ---
if fHigh >= 0.99*Fs/2
    fHigh = 0.495*Fs;
    fprintf('PERINGATAN: fHigh diturunkan ke %.3f Hz (batas Nyquist Fs/2 = %.2f Hz)\n', fHigh, Fs/2);
end

fprintf('\n=== TAHAP 2: PROFIL SINYAL ===\n');
fprintf('N = %d sampel | Fs = %.1f Hz | Ts = %.4f s | T = %.1f s\n', N, Fs, Ts, dur);
fprintf('max = %.4f | min = %.4f | mean = %.4f | std = %.4f\n', ...
        max(x), min(x), mean(x), std(x));

W = t <= showSec;              % indeks potongan 0 - showSec detik

% --- Grafik 1: Raw PPG ---
figure('Name','G1 Raw PPG','Color','w');
plot(t, x, 'LineWidth', 0.8);
style_ax('Grafik 1: Sinyal PPG Mentah (60 s, 100 Hz)', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('PPG raw','Location','northeast');
save_fig(outDir, 'G01_raw');

%% ---------------------------------------------------------------------
%  TAHAP 3. OPERASI DASAR SINYAL
% ---------------------------------------------------------------------
% (a) Amplitude scaling  y(t) = a*x(t)
a1 = 2;  a2 = 0.5;
x_scaled = a1 * x;

% (b) Time shifting  y(t) = x(t - t0)   (delay 1 detik)
t0 = 1;  n0 = round(t0*Fs);
x_shift = [x(1)*ones(n0,1); x(1:end-n0)];

% (c) Time reversal  y(t) = x(-t)
x_rev = flipud(x);

% --- Grafik 2: Amplitude-scaled ---
figure('Name','G2 Scaling','Color','w');
plot(t(W), x(W), 'LineWidth',1); hold on;
plot(t(W), x_scaled(W), '--', 'LineWidth',1);
plot(t(W), a2*x(W), ':', 'LineWidth',1.2);
style_ax('Grafik 2: Amplitude Scaling  y(t)=a\cdotx(t)', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('Asli','a = 2','a = 0.5','Location','northeast');
save_fig(outDir, 'G02_scaling');

% --- Grafik 3: Time-shifted ---
figure('Name','G3 Shift','Color','w');
plot(t(W), x(W), 'LineWidth',1); hold on;
plot(t(W), x_shift(W), '--', 'LineWidth',1);
style_ax('Grafik 3: Time Shifting  y(t)=x(t-t_0), t_0 = 1 s', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('Asli','Delay 1 s','Location','northeast');
save_fig(outDir, 'G03_shift');

% --- Grafik 4: Time-reversed ---
figure('Name','G4 Reversal','Color','w');
plot(t(W), x(W), 'LineWidth',1); hold on;
plot(t(W), x_rev(W), '--', 'LineWidth',1);
style_ax('Grafik 4: Time Reversal  y(t)=x(-t)', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('Asli','Dibalik','Location','northeast');
save_fig(outDir, 'G04_reversal');

%% ---------------------------------------------------------------------
%  TAHAP 5. PENAMBAHAN NOISE (operasi ke-4: penjumlahan sinyal)
% ---------------------------------------------------------------------
sigmaMid = 0.1;
xn = x + sigmaMid*randn(size(x));          % PPG + Gaussian noise

% --- Grafik 5: PPG + noise ---
figure('Name','G5 Noisy','Color','w');
plot(t(W), xn(W), 'r', 'LineWidth',0.8);
style_ax('Grafik 5: PPG + Gaussian Noise (\sigma = 0.1)', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('PPG + noise','Location','northeast');
save_fig(outDir, 'G05_noisy');

% --- Grafik 6: Raw vs noisy ---
figure('Name','G6 Raw vs Noisy','Color','w');
plot(t(W), x(W), 'LineWidth',1.2); hold on;
plot(t(W), xn(W), 'LineWidth',0.6);
style_ax('Grafik 6: Perbandingan Raw vs Noisy PPG', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('Raw','Noisy','Location','northeast');
save_fig(outDir, 'G06_raw_vs_noisy');

%% ---------------------------------------------------------------------
%  TAHAP 6. ANALISIS DOMAIN FREKUENSI (FFT) - sinyal raw
% ---------------------------------------------------------------------
xc = x - mean(x);                           % hilangkan komponen DC dulu
[fR, AR] = one_sided_spectrum(xc, Fs);
mf = fR <= 10;                              % tampilkan sampai 10 Hz

% --- Grafik 7: Spektrum raw ---
figure('Name','G7 Spektrum raw','Color','w');
plot(fR(mf), AR(mf), 'LineWidth',1); hold on;
yl = ylim; patch([fLow fHigh fHigh fLow],[0 0 yl(2) yl(2)],'g', ...
      'FaceAlpha',0.1,'EdgeColor','none');
style_ax('Grafik 7: Spektrum Frekuensi PPG Raw (DC dihilangkan)', 'Frekuensi (Hz)', 'Magnitude');
legend('Raw','Band HR 0.5-4 Hz','Location','northeast');
save_fig(outDir, 'G07_spektrum_raw');

%% ---------------------------------------------------------------------
%  TAHAP 8. FILTERING (Butterworth bandpass 0.5-4 Hz, filtfilt)
% ---------------------------------------------------------------------
xf = bandpass_zero_phase(xc, Fs, fLow, fHigh, filtOrder, haveToolbox);

% --- Grafik 8: Filtered ---
figure('Name','G8 Filtered','Color','w');
plot(t(W), xf(W), 'Color',[0 0.6 0.2], 'LineWidth',1);
style_ax('Grafik 8: PPG Setelah Bandpass Butterworth 0.5-4 Hz', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('Filtered','Location','northeast');
save_fig(outDir, 'G08_filtered');

% --- Grafik 9: Raw vs filtered (+ noisy, sesuai Tahap 8: 3 sinyal) ---
xn_c = xn - mean(xn);
xn_f = bandpass_zero_phase(xn_c, Fs, fLow, fHigh, filtOrder, haveToolbox);
figure('Name','G9 Raw vs Filtered','Color','w');
plot(t(W), xc(W), 'LineWidth',1); hold on;
plot(t(W), xn_c(W), 'LineWidth',0.5, 'Color',[1 0.6 0.6]);
plot(t(W), xf(W), 'LineWidth',1.5, 'Color',[0 0.6 0.2]);
style_ax('Grafik 9: Raw vs Noisy vs Filtered PPG', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('Raw','Noisy','Filtered','Location','northeast');
save_fig(outDir, 'G09_raw_vs_filtered');

%% ---------------------------------------------------------------------
%  TAHAP 7 & 9. HR DARI FFT + FFT SEBELUM/SESUDAH FILTER
% ---------------------------------------------------------------------
band = [fLow fHigh];
[bpmFFT_none, fpk_none] = hr_from_fft(xf, Fs, band, false);   % tanpa window
[bpmFFT_hann, fpk_hann] = hr_from_fft(xf, Fs, band, true);    % window Hann
[bpmFFT_raw,  ~]        = hr_from_fft(xc, Fs, band, false);   % raw (sebelum filter)

[fF, AF] = one_sided_spectrum(xf, Fs);

% --- Grafik 10: Spektrum filtered ---
figure('Name','G10 Spektrum filtered','Color','w');
plot(fR(mf), AR(mf), 'LineWidth',1, 'Color',[0.6 0.75 0.95]); hold on;
plot(fF(mf), AF(mf), 'LineWidth',1.2, 'Color',[0.9 0.4 0.1]);
xline(fpk_none, 'r--', sprintf('f_{peak} = %.3f Hz', fpk_none));
style_ax('Grafik 10: Spektrum Frekuensi Filtered vs Raw', 'Frekuensi (Hz)', 'Magnitude');
legend('Raw','Filtered','Location','northeast');
save_fig(outDir, 'G10_spektrum_filtered');

fprintf('\n=== TAHAP 7 & 9: HR DARI FFT ===\n');
fprintf('Raw      (tanpa window): HR = %.2f BPM\n', bpmFFT_raw);
fprintf('Filtered (tanpa window): f_peak = %.4f Hz -> HR = %.2f BPM\n', fpk_none, bpmFFT_none);
fprintf('Filtered (window Hann) : f_peak = %.4f Hz -> HR = %.2f BPM\n', fpk_hann, bpmFFT_hann);

%% ---------------------------------------------------------------------
%  TAHAP 10 & 11. PEAK DETECTION + HR DARI IBI
% ---------------------------------------------------------------------
[bpmPk, locs, ibi, sdnn] = hr_from_peaks(xf, Fs, promFrac, maxBPM, minBPM, minDistSamples);
[bpmPk10, locs10, ibi10, sdnn10] = hr_from_peaks(xf, Fs, 0.1, maxBPM, minBPM, minDistSamples);

% --- Grafik 11: Hasil peak detection ---
figure('Name','G11 Peak detection','Color','w');
plot(t(W), xf(W), 'LineWidth',1); hold on;
lw = locs(t(locs) <= showSec);
plot(t(lw), xf(lw), 'rv', 'MarkerFaceColor','r');
style_ax(sprintf('Grafik 11: Hasil Peak Detection (%d puncak dalam 60 s)', numel(locs)), ...
         'Waktu (s)', 'Amplitudo (a.u.)');
legend('Filtered','Puncak terdeteksi','Location','northeast');
save_fig(outDir, 'G11_peaks');

fprintf('\n=== TAHAP 10 & 11: HR DARI PEAK DETECTION ===\n');
fprintf('Prominence 30%%: %d puncak | mean IBI = %.4f s | HR = %.2f BPM | SDNN = %.1f ms\n', ...
        numel(locs), mean(ibi), bpmPk, sdnn);
fprintf('Prominence 10%%: %d puncak | IBI min = %.0f ms | HR = %.2f BPM | SDNN = %.1f ms  (<- ada puncak palsu)\n', ...
        numel(locs10), min(diff(locs10)/Fs*1000), bpmPk10, sdnn10);

% --- Grafik tambahan: motion artifact (20-40 s) ---
MA = t >= 20 & t <= 40;
figure('Name','Extra Artifact','Color','w');
subplot(2,1,1); plot(t(MA), x(MA)); 
style_ax('Motion artifact pada rekaman asli (sekitar 25-30 s)', '', 'Amplitudo (a.u.)');
subplot(2,1,2); plot(t(MA), xf(MA)); hold on;
q1 = locs10(t(locs10) >= 20 & t(locs10) <= 40);
q2 = locs(t(locs) >= 20 & t(locs) <= 40);
plot(t(q1), xf(q1), 'o', 'MarkerSize',10, 'Color',[0.95 0.6 0]);
plot(t(q2), xf(q2), 'rv', 'MarkerFaceColor','r');
style_ax('Peak detection: prominence 10% vs 30%', 'Waktu (s)', 'Amplitudo (a.u.)');
legend('Filtered','Prominence 10% (ada puncak palsu)','Prominence 30% (final)','Location','northeast');
save_fig(outDir, 'Extra_artifact');

%% ---------------------------------------------------------------------
%  TAHAP 12. PERBANDINGAN DUA METODE (tabel)
% ---------------------------------------------------------------------
fprintf('\n=== TAHAP 12: PERBANDINGAN METODE ===\n');
Metode   = {'FFT (tanpa window)'; 'FFT (Hann)'; 'Peak detection'};
Besaran  = {sprintf('f_peak=%.3f Hz', fpk_none); sprintf('f_peak=%.3f Hz', fpk_hann); ...
            sprintf('mean IBI=%.3f s', mean(ibi))};
HR_BPM   = round([bpmFFT_none; bpmFFT_hann; bpmPk]*100)/100;
Selisih_vs_Peak = round(abs(HR_BPM - bpmPk)*100)/100;
Selisih_persen  = round(Selisih_vs_Peak./bpmPk*100*100)/100;
tabel12 = table(Metode, Besaran, HR_BPM, Selisih_vs_Peak, Selisih_persen);
disp(tabel12);
disp('Catatan: dataset tidak punya ground truth; selisih dihitung terhadap peak detection.');
disp('Jika punya HR referensi: Error(%) = |HR_est - HR_ref| / HR_ref * 100');

% --- Moving window HR (bonus): HR berubah terhadap waktu ---
win  = round(winSec*Fs);  step = round(5*Fs);
mwT = []; mwB = [];
for s0 = 1:step:(N-win+1)
    seg = xf(s0:s0+win-1);
    mwB(end+1) = hr_from_fft(seg, Fs, band, true); %#ok<SAGROW>
    mwT(end+1) = t(s0);                            %#ok<SAGROW>
end
figure('Name','Extra Moving HR','Color','w');
plot(mwT, mwB, 'o-', 'LineWidth',1.2);
style_ax('Moving-window Heart Rate (window 10 s)', 'Waktu awal window (s)', 'BPM');
legend('BPM (FFT, window 10 s)','Location','northeast');
save_fig(outDir, 'Extra_moving_hr');
fprintf('Moving window: HR bervariasi %.1f - %.1f BPM\n', min(mwB), max(mwB));

%% ---------------------------------------------------------------------
%  TAHAP 13. EKSPERIMEN PENGARUH NOISE (3 level) + Grafik 12
% ---------------------------------------------------------------------
nL = numel(noiseLevels);
res = zeros(nL, 6);   % [sigma, FFT+filt, Peak+filt, nPeak+filt, Peak tanpa filt, nPeak tanpa filt]

figure('Name','G12 Noise levels','Color','w');
subplot(nL+1,1,1);
plot(t(W), xf(W), 'LineWidth',1);
style_ax('Grafik 12: Hasil pada Beberapa Level Noise (filtered + peak)', '', 'Amp.');
legend('Tanpa noise','Location','northeast');

for k = 1:nL
    s  = noiseLevels(k);
    xr = x + s*randn(size(x));
    xr_c = xr - mean(xr);
    xr_f = bandpass_zero_phase(xr_c, Fs, fLow, fHigh, filtOrder, haveToolbox);

    bF = hr_from_fft(xr_f, Fs, band, false);
    [bP, lP]   = hr_from_peaks(xr_f, Fs, promFrac,   maxBPM, minBPM, minDistSamples);
    [bU, lU]   = hr_from_peaks(xr_c, Fs, promFracUnf, maxBPM, minBPM, minDistSamples);   % tanpa filter
    res(k,:) = [s, bF, bP, numel(lP), bU, numel(lU)];

    subplot(nL+1,1,k+1);
    plot(t(W), xr_f(W), 'LineWidth',1); hold on;
    lp = lP(t(lP) <= showSec);
    plot(t(lp), xr_f(lp), 'rv', 'MarkerSize',4, 'MarkerFaceColor','r');
    ylabel('Amp.'); grid on;
    legend(sprintf('\\sigma = %.2f', s), 'Location','northeast');
end
xlabel('Waktu (s)');
save_fig(outDir, 'G12_noise_levels');

fprintf('\n=== TAHAP 13: EKSPERIMEN NOISE ===\n');
tabelNoise = array2table(res, 'VariableNames', ...
    {'Sigma','FFT_filter_BPM','Peak_filter_BPM','nPeak_filter','Peak_tanpaFilter_BPM','nPeak_tanpaFilter'});
disp(tabelNoise);

%% ---------------------------------------------------------------------
%  RINGKASAN AKHIR
% ---------------------------------------------------------------------
fprintf('\n================ RINGKASAN ================\n');
fprintf('HR (FFT, tanpa window)  : %.2f BPM\n', bpmFFT_none);
fprintf('HR (FFT, window Hann)   : %.2f BPM\n', bpmFFT_hann);
fprintf('HR (Peak detection)     : %.2f BPM  (%d puncak, SDNN %.1f ms)\n', bpmPk, numel(locs), sdnn);
fprintf('Selisih FFT - Peak      : %.2f BPM\n', abs(bpmFFT_none - bpmPk));
fprintf('Grafik tersimpan di folder: %s\n', outDir);

%% =====================================================================
%  FUNGSI LOKAL (harus di akhir file)
% =====================================================================

function style_ax(ttl, xl, yl)
% Judul, label sumbu (dengan satuan), dan grid -> wajib di setiap grafik
    title(ttl, 'FontWeight','bold');
    xlabel(xl); ylabel(yl);
    grid on;
end

function save_fig(outDir, name)
% Simpan figure aktif sebagai PNG
    try
        exportgraphics(gcf, fullfile(outDir, [name '.png']), 'Resolution', 150);
    catch
        saveas(gcf, fullfile(outDir, [name '.png']));
    end
end

function [f, A] = one_sided_spectrum(sig, Fs)
% Spektrum amplitudo satu sisi (0 .. Fs/2)
    sig = sig(:);
    n = numel(sig);
    Y = fft(sig);
    A = 2/n * abs(Y(1:floor(n/2)+1));
    f = (0:floor(n/2))' * Fs/n;
end

function y = bandpass_zero_phase(sig, Fs, lo, hi, ord, haveToolbox)
% Butterworth bandpass + filtfilt (zero-phase, tanpa pergeseran waktu).
    sig = sig(:);
    if haveToolbox
        Wn = [lo hi] / (Fs/2);
        [b, a] = butter(ord, Wn, 'bandpass');
        y = filtfilt(b, a, sig);
    else
        % CADANGAN (tanpa toolbox): masker frekuensi di domain FFT, juga zero-phase
        n = numel(sig);
        Y = fft(sig);
        f = (0:n-1)' * Fs/n;
        f(f > Fs/2) = f(f > Fs/2) - Fs;
        mask = abs(f) >= lo & abs(f) <= hi;
        y = real(ifft(Y .* mask));
    end
end

function [bpm, fpeak] = hr_from_fft(sig, Fs, band, useHann)
% HR = 60 * f_peak, f_peak = frekuensi dominan pada rentang fisiologis.
% Zero-padding x4 + interpolasi parabolik untuk presisi sub-bin.
    sig = sig(:);
    n = numel(sig);
    if useHann
        w = 0.5*(1 - cos(2*pi*(0:n-1)'/(n-1)));    % window Hann
        sig = sig .* w;
    end
    nfft = 4*n;
    Y = fft(sig, nfft);
    amp = 2/n * abs(Y(1:nfft/2));
    f = (0:nfft/2-1)' * Fs/nfft;

    idx = find(f >= band(1) & f <= band(2));
    [~, kk] = max(amp(idx));
    k = idx(kk);

    delta = 0;
    if k > 1 && k < numel(amp)
        al = amp(k-1); be = amp(k); ga = amp(k+1);
        den = al - 2*be + ga;
        if den ~= 0, delta = 0.5*(al - ga)/den; end
    end
    fpeak = (k - 1 + delta) * Fs/nfft;
    bpm = 60 * fpeak;
end

function [bpm, locs, ibi, sdnn] = hr_from_peaks(sig, Fs, promFrac, maxBPM, minBPM, minDistSamples)
% Peak detection -> IBI -> HR = 60 / mean(IBI)
    sig = sig(:);
    if isempty(minDistSamples)
        minDist = floor(Fs*60/maxBPM);              % MinPeakDistance otomatis (sampel)
    else
        minDist = minDistSamples;                   % diisi manual (skenario demo)
    end
    rangeAmp = max(sig) - min(sig);
    if exist('findpeaks','file')
        [~, locs] = findpeaks(sig, 'MinPeakDistance', minDist, ...
                              'MinPeakProminence', promFrac*rangeAmp);
    else
        locs = simple_peaks(sig, minDist, min(sig) + 0.6*rangeAmp);   % CADANGAN
    end
    locs = locs(:);
    if numel(locs) < 2
        bpm = NaN; ibi = []; sdnn = NaN; return;
    end
    ibiAll = diff(locs)/Fs;                         % detik
    valid  = ibiAll >= 60/220 & ibiAll <= 60/minBPM;      % buang IBI di luar 40-220 BPM
    ibi    = ibiAll(valid);
    bpm    = 60/mean(ibi);
    sdnn   = std(ibi)*1000;                         % ms
end

function locs = simple_peaks(sig, minDist, thr)
% Pengganti findpeaks: maksimum lokal di atas ambang + jarak minimum
    cand = find(sig(2:end-1) > sig(1:end-2) & sig(2:end-1) >= sig(3:end) ...
                & sig(2:end-1) > thr) + 1;
    [~, ord] = sort(sig(cand), 'descend');
    cand = cand(ord);
    keep = [];
    for k = 1:numel(cand)
        if all(abs(cand(k) - keep) >= minDist)
            keep(end+1) = cand(k); %#ok<AGROW>
        end
    end
    locs = sort(keep(:));
end

