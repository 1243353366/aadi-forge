package canary

import "testing"

func TestSensorAllowlistAndCap(t *testing.T) {
	s := New(2)
	if _, err := s.Record("ip_address"); err == nil {
		t.Fatal("non-allowlisted kind accepted")
	}
	s.Record("canary_hit")
	s.Record("legitimate_pass")
	ok, _ := s.Record("canary_hit")
	if ok || s.Dropped != 1 {
		t.Fatal("cap not enforced")
	}
}

func TestAccountBounds(t *testing.T) {
	if _, err := Account(4096, true, true, true); err == nil {
		t.Fatal("external callback accepted")
	}
	if _, err := Account(4096, false, true, false); err == nil {
		t.Fatal("undisclosed accepted")
	}
	tok, err := Account(4096, true, true, false)
	if err != nil || tok != 1024 {
		t.Fatalf("tok=%d err=%v", tok, err)
	}
}
