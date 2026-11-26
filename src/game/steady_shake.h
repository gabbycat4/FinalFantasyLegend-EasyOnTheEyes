// Screen Shake Off: marks a running battle shake routine for the renderer (emu::Wsc::steady_shake), so the
// picture can be drawn at the scroll the shake started from. Presentation only: the routine itself still
// writes every offset, waits the same frames and restores the scroll as the original does.
#pragma once

#include "game/machine.h"

#include <cstddef>

namespace sawgod::game {

class ShakeScope {
  public:
    explicit ShakeScope(Machine &m) : w_(m.wsc()) {
        if (w_.shake_depth++ == 0)
            for (size_t i = 0; i < w_.shake_rest.size(); ++i)
                w_.shake_rest[i] = w_.io[0x10 + i];
    }
    ~ShakeScope() { --w_.shake_depth; } // also on a cancelled fiber (game/fiber.h unwinds)
    ShakeScope(const ShakeScope &) = delete;
    ShakeScope &operator=(const ShakeScope &) = delete;

  private:
    emu::Wsc &w_;
};

} // namespace sawgod::game
