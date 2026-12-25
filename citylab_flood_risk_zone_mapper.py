# ward: elevation m, impervious %, drain capacity mm/hr, population, area km2
WARDS = [("Riverbank Low", 8, 55, 18, 42000, 2.1), ("Old City", 14, 88, 22, 68000, 3.4),
         ("CBD", 18, 94, 30, 25000, 1.8), ("Lake Town", 11, 62, 16, 38000, 2.6),
         ("Hill Suburb", 42, 48, 35, 31000, 4.2), ("Industrial Flats", 10, 90, 20, 12000, 3.0),
         ("Garden Colony", 24, 40, 32, 29000, 2.9), ("Airport District", 20, 85, 28, 9000, 5.1)]
STORM_MM_HR = 65   # 1-in-25-year design storm intensity
RIVER_LEVEL_M = 9.5

def runoff_m3s(impervious_pct, area_km2, intensity=STORM_MM_HR):
    c = 0.25 + 0.65 * impervious_pct / 100      # runoff coefficient
    return c * intensity * area_km2 / 3.6       # rational method Q = C i A / 3.6

def risk_score(ward):
    name, elev, imperv, drain, pop, area = ward
    score = 0.0
    score += max(0, (25 - elev)) * 1.6                       # low-lying
    score += max(0, (RIVER_LEVEL_M + 3 - elev)) * 6          # near river level
    score += imperv * 0.35                                   # sealed surfaces
    score += max(0, STORM_MM_HR - drain) * 0.9               # drain shortfall
    return min(100.0, score)

def main():
    rows = sorted(((risk_score(w), w) for w in WARDS), reverse=True)
    print(f"Design storm: {STORM_MM_HR} mm/hr, river level {RIVER_LEVEL_M} m\n")
    print(f"{'Ward':<18}{'Risk':>6}{'Class':<10}{'Runoff m3/s':>12}{'People':>9}")
    exposed = 0
    for score, ward in rows:
        cls = "HIGH" if score >= 60 else "Medium" if score >= 35 else "Low"
        if cls == "HIGH": exposed += ward[4]
        print(f"{ward[0]:<18}{score:>6.0f}{cls:<10}{runoff_m3s(ward[2], ward[5]):>12.1f}{ward[4]:>9,}")
    print(f"\nPopulation in HIGH-risk wards: {exposed:,}")
    worst = rows[0][1]
    print(f"Priority ward: {worst[0]} - raise drain capacity from {worst[3]} to "
          f"{STORM_MM_HR} mm/hr and add detention ponds to cut peak runoff.")

if __name__ == "__main__":
    main()
