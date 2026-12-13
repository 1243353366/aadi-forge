// Package canary: aggregate counts only. No IP, identity, text, or
// external callback. Pixel cost accounting is a bounded own-endpoint
// simulator; it never charges or triggers third parties.
package canary

import (
	"errors"
	"sync"
)

var kinds = map[string]bool{
	"canary_hit": true, "tarpit_routed": true,
	"tamper_detected": true, "legitimate_pass": true,
}

type Sensor struct {
	mu      sync.Mutex
	cap     int
	counts  map[string]int
	dropped int
}

func New(cap int) *Sensor {
	return &Sensor{cap: cap, counts: map[string]int{}}
}

func (s *Sensor) Record(kind string) (bool, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.counts == nil {
		s.counts = map[string]int{}
	}
	if s.cap <= 0 {
		return false, errors.New("cap must be positive")
	}
	if !kinds[kind] {
		return false, errors.New("kind not allowlisted")
	}
	total := 0
	for _, v := range s.counts {
		total += v
	}
	if total >= s.cap {
		s.dropped++
		return false, nil
	}
	s.counts[kind]++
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
	return bytesServed / 4, nil
}

// Dropped reports records refused over cap.
func (s *Sensor) Dropped() int { s.mu.Lock(); defer s.mu.Unlock(); return s.dropped }

// Counts returns a copy of aggregate counts.
func (s *Sensor) Counts() map[string]int {
	s.mu.Lock()
	defer s.mu.Unlock()
	out := make(map[string]int, len(s.counts))
	for k, v := range s.counts {
		out[k] = v
	}
	return out
}
