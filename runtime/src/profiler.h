// Sampling profiler (Windows; no-op elsewhere). See profiler.cpp.
#pragma once

namespace lp2::profiler
{
    void Start(double seconds);     // 0 = until Toggle()
    void Toggle();                  // F10
    void StartFromEnv();            // LP2_PROFILE=<seconds>[,<delay>]
}
