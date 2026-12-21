{ config, ... }:
let
  # Keys where ctrl+<key> is rewritten to cmd+<key> (shift is passed through,
  # so ctrl+shift+z -> cmd+shift+z, ctrl+shift+t -> cmd+shift+t, etc.)
  remappedKeys = [
    "a" # select all
    "c" # copy
    "v" # paste
    "x" # cut
    "z" # undo (ctrl+shift+z = redo)
    "s" # save
    "f" # find
    "t" # new tab
    "w" # close tab
    "n" # new window
    "l" # address bar
    "r" # reload
  ];

  # Apps where control should stay control (shell signals, tmux, readline, nvim).
  # Find bundle ids with: mdls -name kMDItemCFBundleIdentifier /Applications/Foo.app
  excludedApps = [
    "^org\\.alacritty$"
    "^com\\.apple\\.Terminal$"
  ];

  ctrlToCmd = key: {
    type = "basic";
    from = {
      key_code = key;
      modifiers = {
        mandatory = [ "control" ];
        optional = [ "shift" ];
      };
    };
    to = [
      {
        key_code = key;
        modifiers = [ "command" ];
      }
    ];
    conditions = [
      {
        type = "frontmost_application_unless";
        bundle_identifiers = excludedApps;
      }
    ];
  };
in
{
  homebrew.casks = [ "karabiner-elements" ];

  home-manager.users.${config.primaryUser} = {
    # Note: this file is a read-only symlink into the nix store, so changes
    # made in the Karabiner UI will not persist. Edit this module instead.
    xdg.configFile."karabiner/karabiner.json".text = builtins.toJSON {
      profiles = [
        {
          name = "Default";
          selected = true;
          virtual_hid_keyboard.keyboard_type_v2 = "ansi";
          complex_modifications.rules = [
            {
              description = "Ctrl shortcuts act as Cmd (except in terminals)";
              manipulators = map ctrlToCmd remappedKeys;
            }
          ];
        }
      ];
    };
  };
}
