%% STEP 03 — ANALISIS DOMAIN FREKUENSI RAW (TAHAP 6)
% Input  : x, Fs, fLow, fHigh
% Output : xc (DC removed), fR, AR + Grafik 7 (Spektrum Raw)
if ~exist('x','var'), step01_load_signal; end

xc = x - mean(x);
Y  = fft(xc);
AR = 2/N * abs(Y(1:floor(N/2)+1));
fR = (0:floor(N/2))' * Fs/N;
mf = fR <= 10;

figure('Name','Step 03: Spektrum Raw','Color','w');
plot(fR(mf), AR(mf), 'LineWidth', 1); hold on;
yl = ylim; patch([fLow fHigh fHigh fLow],[0 0 yl(2) yl(2)],'g','FaceAlpha',0.1,'EdgeColor','none');
grid on;
title('Grafik 7: Spektrum Frekuensi PPG Raw (DC dihilangkan)');
xlabel('Frekuensi (Hz)'); ylabel('Magnitude');
legend('Raw','Band HR 0.5-4 Hz');
