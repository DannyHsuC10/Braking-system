# Hydraulic Model 液壓設計工作台

可在畫布上配置液壓缸、油管與避震器，求解靜態油壓、缸位移與反力，也可執行瞬態模擬。需要 Python 3.10 以上。安裝時會一併安裝 NumPy，圖形介面需要 Python 的 Tkinter。

## 獨立安裝與啟動

可以複製整個 `Hydraulic_model` 資料夾到任意位置，或使用由它建置的 wheel。以下指令使用已選定的 Python 環境。

```powershell
python -m pip install "D:\Tools\Hydraulic_model"
python -m Hydraulic_model.workbench
```

安裝後也可執行 `hydraulic-workbench`。在 Windows 上也可以在已啟用的虛擬環境執行 `Start-HydraulicWorkbench.bat`，或在套件資料夾內建立 `.venv` 後雙擊批次檔。若要使用二缸和三缸命令列範例的繪圖功能，執行 `python -m pip install "D:\Tools\Hydraulic_model[plot]"` 安裝 Matplotlib。

從套件原始碼建立可搬移的 wheel：

```powershell
python -m pip wheel --no-deps "D:\Tools\Hydraulic_model" -w dist
```

## 在多體系統內使用

把搬移後的資料夾或 wheel 安裝到 **啟動 `MultibodyGeometryLab` 的同一套 Python 環境**。套件中保留 `Hydraulic_model` 匯入名稱，因此多體視窗可載入原有的「液壓設計」頁籤，專案 JSON 裡的 `hydraulic_design` 也可繼續驗證和求解。
