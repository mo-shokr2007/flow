import "dart:ui";

import "package:flow/data/flow_icon.dart";
import "package:flow/theme/flow_color_scheme.dart";
import "package:flow/theme/flow_theme_group.dart";
import "package:material_symbols_icons_flow/symbols.dart";

/// Masareef's own accent: the gold of the app icon, so the icon, titles,
/// buttons and category icons read as one palette on the dark glass surface.
final FlowColorScheme masareefGold = FlowColorScheme(
  name: "masareefGold",
  iconName: "shadeOfViolet",
  isDark: true,
  surface: const Color(0xff141414),
  onSurface: const Color(0xfff6f1e7),
  primary: const Color(0xfff3c97d),
  onPrimary: const Color(0xff1a1408),
  secondary: const Color(0xff050505),
  onSecondary: const Color(0xfff6f1e7),
  customColors: FlowCustomColors(
    income: Color(0xFF32CC70),
    expense: Color(0xFFFF4040),
    semi: Color(0xFF9a8f7c),
  ),
);

final FlowThemeGroup masareefDarks = FlowThemeGroup(
  name: "Masareef Dark",
  icon: FlowIconData.icon(Symbols.dark_mode_rounded),
  schemes: [masareefGold],
);
