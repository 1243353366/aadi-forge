// Package canary: aggregate counts only. No IP, identity, text, or
// external callback. Pixel cost accounting is a bounded own-endpoint
// simulator; it never charges or triggers third parties.
package canary

import (
	"errors"
	"sync"
)

var Kinds = map[string]bool{
	"canary_hit": true, "tarpit_routed": true,
	"tamper_detected": true, "legitimate_pass": true,
}

type Sensor struct {
	mu sync.Mutex
	Cap     int
	Counts  map[string]int
	Dropped int
}

func New(cap int) *Sensor {
	return &Sensor{Cap: cap, Counts: map[string]int{}}
}

func (s *Sensor) Record(kind string) (bool, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.Counts == nil {
		s.Counts = map[string]int{}
	}
	if s.Cap <= 0 {
		return false, errors.New("cap must be positive")
	}
	if !Kinds[kind] {
		return false, errors.New("kind not allowlisted")
	}
	total := 0
	for _, v := range s.Counts {
		total += v
	}
	if total >= s.Cap {
		s.Dropped++
		return false, nil
	}
	s.Counts[kind]++
	return true, nil
}

const MaxBytes = 65536

// Account estimates context tokens for bytes served from your own
// disclosed endpoint. ChargedToOthers is always false by construction.
func Account(bytesServed int, disclosed, ownEndpoint, externalCallback bool) (int, error) {
	if externalCallback {
		return 0, errors.New("external callbacks refused")
	}
	if !ownEndpoint {
		return 0, errors.New("own endpoint only")
	}
	if !disclosed {
		return 0, errors.New("disclosure before click required")
	}
	if bytesServed < 0 || bytesServed > MaxBytes {
		return 0, errors.New("bytes out of bounds")
	}
	tokens := bytesServed / 4
	if tokens > 16384 {
		tokens = 16384
	}
	return tokens, nil
}
