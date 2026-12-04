from calibrate import compute_calibration

def fake_servo(angle):
    """Simulated joint: centerDeg 80, 11.11 us/deg, encoder reversed with zero at raw 500.

    Going from 0 to 90 deg the raw count drops from 500 through 0 and wraps to 3572.
    """
    pulse = 1500 + (angle - 80) * 11.11
    raw = round(500 - angle * 4096 / 360) % 4096
    return pulse, raw


def test_recovers_servo_and_encoder_constants():
    p1, r1 = fake_servo(0)
    p2, r2 = fake_servo(90)
    center_deg, us_per_deg, enc_dir, enc_zero_raw = compute_calibration(0, p1, r1, 90, p2, r2)
    assert abs(center_deg - 80) < 0.01
    assert abs(us_per_deg - 11.11) < 0.01
    assert enc_dir == -1
    assert enc_zero_raw == 500


def test_joint_without_encoder():
    _, _, enc_dir, enc_zero_raw = compute_calibration(0, 1000, -1, 90, 2000, -1)
    assert (enc_dir, enc_zero_raw) == (1, 0)
