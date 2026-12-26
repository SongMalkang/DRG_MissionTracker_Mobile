import 'package:flutter_test/flutter_test.dart';
import 'package:drg_mission_tracker/data/overclock_data.dart';

void main() {
  final overclocks = [
    for (final d in allDwarves)
      for (final w in d.weapons) ...w.overclocks,
  ];

  test('시즌 7 포함 182개, id 중복 없음', () {
    expect(overclocks.length, 182);
    expect(overclocks.map((o) => o.id).toSet().length, overclocks.length);
  });
}
