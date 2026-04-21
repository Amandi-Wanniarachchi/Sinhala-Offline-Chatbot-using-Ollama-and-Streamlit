$max_retries = 20
$retry_count = 0
$success = $false

Write-Host "Starting Ollama model download with auto-resume..." -ForegroundColor Cyan

while (-not $success -and $retry_count -lt $max_retries) {
    Write-Host "`n[Attempt $($retry_count + 1) of $max_retries] Pulling Tharusha_Dilhara_Jayadeera/singemma..." -ForegroundColor Yellow
    
    # Run the pull command
    ollama pull Tharusha_Dilhara_Jayadeera/singemma
    
    if ($LASTEXITCODE -eq 0) {
        $success = $true
        Write-Host "`n✅ Model pulled successfully!" -ForegroundColor Green
        
        # Copy the model to the expected alias
        Write-Host "Aliasing model to 'singemma'..." -ForegroundColor Cyan
        ollama cp Tharusha_Dilhara_Jayadeera/singemma singemma
        Write-Host "✅ Alias created successfully! You can now run your app." -ForegroundColor Green
        
    } else {
        $retry_count++
        Write-Host "`n⚠️ Pull failed (likely due to network timeout). Retrying in 5 seconds..." -ForegroundColor Red
        Start-Sleep -Seconds 5
    }
}

if (-not $success) {
    Write-Host "`n❌ Failed to pull the model after $max_retries attempts. Please check your internet connection." -ForegroundColor Red
}
