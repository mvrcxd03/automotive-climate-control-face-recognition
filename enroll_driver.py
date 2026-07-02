from profiles import load_profiles, save_profiles, create_driver_profile
from face_lbph import enroll_samples

def main():
    display_name = input("Nume afisat: ").strip()
    if not display_name:
        print("Nume invalid.")
        return

    try:
        setpoint = float(input("Temperatura preferata (16 - 26 °C): ").strip())
    except ValueError:
        setpoint = 22.0

    setpoint = max(16.0, min(26.0, setpoint))

    profiles = load_profiles()
    driver_id, profile = create_driver_profile(display_name, setpoint)
    profiles[driver_id] = profile
    save_profiles(profiles)

    print(f"Profil creat: {display_name} (T_set={setpoint:.1f}°C)")
    print("Se captureaza mostre...")

    saved = enroll_samples(driver_id, num_samples=25)
    print(f"Mostre salvate: {saved}")

if __name__ == "__main__":
    main()