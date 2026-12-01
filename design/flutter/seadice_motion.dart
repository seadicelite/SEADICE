// SEADICE 共通の動き（2026-12-01）。追加パッケージなし・この1ファイルだけで動く。
// 正本は SEADICE/design/flutter/seadice_motion.dart。各アプリへは
//   python3 scripts/apply_app_motion.py <アプリのフォルダ>
// で lib/seadice_motion.dart にコピーする（直すときは正本を直して再コピー）。
//
// 端末の「視差効果を減らす」がオンなら、どの部品も動かさずに最終の形を出す。
// 1画面で使う動きは1〜2個まで。煽り（点滅・カウントダウン・盛った数字）には使わない。
//
// 番号は「LPで使える動き16選」に合わせている。10・13・14は Flutter 標準で足りる:
//   10 スティッキーヘッダー → SliverAppBar(pinned: true)
//   13 アコーディオン       → ExpansionTile
//   14 スライダー           → PageView ＋ SdPageDots（このファイル）
import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/semantics.dart';
import 'package:flutter/services.dart';

bool _still(BuildContext context) => MediaQuery.maybeDisableAnimationsOf(context) ?? false;

const _ease = Cubic(.2, .7, .2, 1);

/// 01 フェードアップ / 02 スタッガー（index を渡すと 70ms ずつ遅れて順に出る）
class SdFadeUp extends StatelessWidget {
  const SdFadeUp({super.key, required this.child, this.index = 0, this.delay = Duration.zero, this.offset = 14});
  final Widget child;
  final int index;
  final Duration delay;
  final double offset;

  @override
  Widget build(BuildContext context) {
    if (_still(context)) return child;
    final wait = delay + Duration(milliseconds: 70 * math.min(index, 8));
    return _Delayed(
      wait: wait,
      builder: (go) => TweenAnimationBuilder<double>(
        tween: Tween(begin: 0, end: go ? 1 : 0),
        duration: const Duration(milliseconds: 500),
        curve: _ease,
        child: child,
        builder: (_, t, c) => Opacity(opacity: t, child: Transform.translate(offset: Offset(0, offset * (1 - t)), child: c)),
      ),
    );
  }
}

class _Delayed extends StatefulWidget {
  const _Delayed({required this.wait, required this.builder});
  final Duration wait;
  final Widget Function(bool go) builder;
  @override
  State<_Delayed> createState() => _DelayedState();
}

class _DelayedState extends State<_Delayed> {
  bool _go = false;
  Timer? _t;
  @override
  void initState() {
    super.initState();
    if (widget.wait == Duration.zero) {
      WidgetsBinding.instance.addPostFrameCallback((_) => mounted ? setState(() => _go = true) : null);
    } else {
      _t = Timer(widget.wait, () => mounted ? setState(() => _go = true) : null);
    }
  }

  @override
  void dispose() {
    _t?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => widget.builder(_go);
}

/// 03 パララックス: スクロールに合わせて背景（写真など）だけ遅れて動く。ListView の先頭などに置く
class SdParallax extends StatelessWidget {
  const SdParallax({super.key, required this.controller, required this.child, this.height = 220, this.factor = .4});
  final ScrollController controller;
  final Widget child;
  final double height, factor;

  @override
  Widget build(BuildContext context) {
    if (_still(context)) return SizedBox(height: height, width: double.infinity, child: child);
    return SizedBox(
      height: height,
      width: double.infinity,
      child: ClipRect(
        child: AnimatedBuilder(
          animation: controller,
          child: child,
          builder: (_, c) {
            final y = controller.hasClients ? controller.offset.clamp(0.0, height) * factor : 0.0;
            return Transform.translate(offset: Offset(0, y), child: c);
          },
        ),
      ),
    );
  }
}

/// 04 カウントアップ: 記録・連続日数・点数など「本当の数字」に使う
class SdCountUp extends StatelessWidget {
  const SdCountUp(this.value, {super.key, this.style, this.from = 0, this.format, this.duration = const Duration(milliseconds: 900)});
  final int value, from;
  final TextStyle? style;
  final String Function(int)? format;
  final Duration duration;

  @override
  Widget build(BuildContext context) {
    final f = format ?? (v) => '$v';
    final s = (style ?? DefaultTextStyle.of(context).style).copyWith(fontFeatures: const [FontFeature.tabularFigures()]);
    if (_still(context)) return Text(f(value), style: s);
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: from.toDouble(), end: value.toDouble()),
      duration: duration,
      curve: Curves.easeOutCubic,
      builder: (_, v, _) => Text(f(v.round()), style: s, semanticsLabel: f(value)),
    );
  }
}

/// 05 マーキー: 横に流し続ける。読ませたい物には使わない（バッジ・飾りの並び程度）
class SdMarquee extends StatefulWidget {
  const SdMarquee({super.key, required this.children, this.gap = 12, this.speed = 30, this.height = 40});
  final List<Widget> children;
  final double gap, speed, height;
  @override
  State<SdMarquee> createState() => _SdMarqueeState();
}

class _SdMarqueeState extends State<SdMarquee> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(vsync: this, duration: const Duration(seconds: 1))..repeat();
  final _key = GlobalKey();
  double _w = 0, _x = 0;
  Duration _last = Duration.zero;

  @override
  void initState() {
    super.initState();
    _c.addListener(() {
      final now = _c.lastElapsedDuration ?? Duration.zero;
      final dt = (now - _last).inMicroseconds / 1e6;
      _last = now;
      if (_w == 0) _w = (_key.currentContext?.size?.width ?? 0);
      if (_w > 0 && dt > 0 && dt < .2) setState(() => _x = (_x + widget.speed * dt) % _w);
    });
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  Widget _row([Key? k]) => Row(key: k, mainAxisSize: MainAxisSize.min, children: [
        for (final w in widget.children) Padding(padding: EdgeInsets.only(right: widget.gap), child: w),
      ]);

  @override
  Widget build(BuildContext context) {
    if (_still(context)) {
      return SizedBox(height: widget.height, child: SingleChildScrollView(scrollDirection: Axis.horizontal, child: _row()));
    }
    return SizedBox(
      height: widget.height,
      child: ClipRect(
        child: OverflowBox(
          alignment: Alignment.centerLeft,
          maxWidth: double.infinity,
          child: Transform.translate(offset: Offset(-_x, 0), child: Row(mainAxisSize: MainAxisSize.min, children: [_row(_key), _row(), _row()])),
        ),
      ),
    );
  }
}

/// 06 スプリットテキスト: 1字ずつ下から出す（タイトル・結果発表）
class SdSplitText extends StatelessWidget {
  const SdSplitText(this.text, {super.key, this.style, this.step = const Duration(milliseconds: 35), this.delay = Duration.zero});
  final String text;
  final TextStyle? style;
  final Duration step, delay;

  @override
  Widget build(BuildContext context) {
    if (_still(context)) return Text(text, style: style);
    final chars = text.characters.toList();
    return Semantics(
      label: text,
      child: ExcludeSemantics(
        child: Wrap(children: [
          for (var i = 0; i < chars.length; i++)
            _Delayed(
              wait: delay + step * i,
              builder: (go) => TweenAnimationBuilder<double>(
                tween: Tween(begin: 0, end: go ? 1 : 0),
                duration: const Duration(milliseconds: 420),
                curve: _ease,
                builder: (_, t, c) => ClipRect(child: Opacity(opacity: t, child: Transform.translate(offset: Offset(0, 12 * (1 - t)), child: c))),
                child: Text(chars[i], style: style),
              ),
            ),
        ]),
      ),
    );
  }
}

/// 07 タイプライター: 診断結果・AIの返答を1字ずつ出す。タップで全文をすぐ出せる
class SdTypewriter extends StatefulWidget {
  const SdTypewriter(this.text, {super.key, this.style, this.step = const Duration(milliseconds: 28), this.onDone, this.textAlign});
  final String text;
  final TextStyle? style;
  final Duration step;
  final VoidCallback? onDone;
  final TextAlign? textAlign;
  @override
  State<SdTypewriter> createState() => _SdTypewriterState();
}

class _SdTypewriterState extends State<SdTypewriter> {
  Timer? _t;
  int _n = 0;
  late List<String> _chars;

  @override
  void initState() {
    super.initState();
    _start();
  }

  @override
  void didUpdateWidget(SdTypewriter old) {
    super.didUpdateWidget(old);
    if (old.text != widget.text) _start();
  }

  void _start() {
    _t?.cancel();
    _chars = widget.text.characters.toList();
    _n = 0;
    _t = Timer.periodic(widget.step, (t) {
      if (!mounted) return t.cancel();
      setState(() => _n++);
      if (_n >= _chars.length) _finish();
    });
  }

  void _finish() {
    _t?.cancel();
    if (mounted) setState(() => _n = _chars.length);
    widget.onDone?.call();
  }

  @override
  void dispose() {
    _t?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_still(context)) {
      if (_n < _chars.length) WidgetsBinding.instance.addPostFrameCallback((_) => _finish());
      return Text(widget.text, style: widget.style, textAlign: widget.textAlign);
    }
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTap: _n < _chars.length ? _finish : null,
      child: Semantics(
        label: widget.text,
        child: ExcludeSemantics(
          // 全文ぶんの高さを先に取って、文字が増えても下の物が動かないようにする
          child: Stack(children: [
            Opacity(opacity: 0, child: Text(widget.text, style: widget.style, textAlign: widget.textAlign)),
            Text(_chars.take(_n).join(), style: widget.style, textAlign: widget.textAlign),
          ]),
        ),
      ),
    );
  }
}

/// 08 押すと沈む（スマホ）／ホバーで浮く（Mac）。軽い振動つき
class SdPressable extends StatefulWidget {
  const SdPressable({super.key, required this.child, this.onTap, this.haptic = true});
  final Widget child;
  final VoidCallback? onTap;
  final bool haptic;
  @override
  State<SdPressable> createState() => _SdPressableState();
}

class _SdPressableState extends State<SdPressable> {
  bool _down = false, _hover = false;

  @override
  Widget build(BuildContext context) {
    final still = _still(context);
    final scale = still ? 1.0 : (_down ? .97 : 1.0);
    final lift = still ? 0.0 : (_hover && !_down ? -2.0 : 0.0);
    return MouseRegion(
      cursor: widget.onTap != null ? SystemMouseCursors.click : MouseCursor.defer,
      onEnter: (_) => setState(() => _hover = true),
      onExit: (_) => setState(() => _hover = false),
      child: GestureDetector(
        onTapDown: (_) => setState(() => _down = true),
        onTapCancel: () => setState(() => _down = false),
        onTapUp: (_) => setState(() => _down = false),
        onTap: widget.onTap == null
            ? null
            : () {
                if (widget.haptic) HapticFeedback.selectionClick();
                widget.onTap!();
              },
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 150),
          curve: Curves.easeOut,
          transform: Matrix4.translationValues(0, lift, 0),
          child: AnimatedScale(scale: scale, duration: const Duration(milliseconds: 120), child: widget.child),
        ),
      ),
    );
  }
}

/// 09 シャイン: 大事なボタン1つだけに。光は数秒おきに1回だけ通る
class SdShine extends StatefulWidget {
  const SdShine({super.key, required this.child, this.every = const Duration(seconds: 4), this.radius = 12});
  final Widget child;
  final Duration every;
  final double radius;
  @override
  State<SdShine> createState() => _SdShineState();
}

class _SdShineState extends State<SdShine> with SingleTickerProviderStateMixin {
  late final AnimationController _c;

  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: widget.every)..repeat();
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_still(context)) return widget.child;
    return ClipRRect(
      borderRadius: BorderRadius.circular(widget.radius),
      child: Stack(children: [
        widget.child,
        Positioned.fill(
          child: IgnorePointer(
            child: AnimatedBuilder(
              animation: _c,
              builder: (_, _) {
                // 周期の最初の 0.7 秒だけ光が左から右へ通る
                final run = 700 / widget.every.inMilliseconds;
                final p = _c.value / run;
                if (p > 1) return const SizedBox.shrink();
                final x = -1.5 + 3 * p;
                return DecoratedBox(
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment(x - .5, -1),
                      end: Alignment(x + .5, 1),
                      colors: const [Color(0x00FFFFFF), Color(0x55FFFFFF), Color(0x00FFFFFF)],
                    ),
                  ),
                );
              },
            ),
          ),
        ),
      ]),
    );
  }
}

/// 11 読了バー: スクロールした割合を上端の細い線で出す（記事・長い説明・クイズ）
class SdReadProgress extends StatelessWidget {
  const SdReadProgress({super.key, required this.controller, this.color, this.height = 2});
  final ScrollController controller;
  final Color? color;
  final double height;

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: controller,
      builder: (_, _) {
        double p = 0;
        if (controller.hasClients && controller.position.hasContentDimensions) {
          final max = controller.position.maxScrollExtent;
          p = max <= 0 ? 1 : (controller.offset / max).clamp(0.0, 1.0);
        }
        return SizedBox(
          height: height,
          child: Align(
            alignment: Alignment.centerLeft,
            child: FractionallySizedBox(
              widthFactor: p,
              child: ColoredBox(color: color ?? Theme.of(context).colorScheme.primary, child: const SizedBox.expand()),
            ),
          ),
        );
      },
    );
  }
}

/// 12 ケンバーンズ: 写真にゆっくり寄っていく（行って戻るを繰り返す）
class SdKenBurns extends StatefulWidget {
  const SdKenBurns({super.key, required this.child, this.zoom = 1.08, this.duration = const Duration(seconds: 12)});
  final Widget child;
  final double zoom;
  final Duration duration;
  @override
  State<SdKenBurns> createState() => _SdKenBurnsState();
}

class _SdKenBurnsState extends State<SdKenBurns> with SingleTickerProviderStateMixin {
  late final AnimationController _c;

  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: widget.duration)..repeat(reverse: true);
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_still(context)) return ClipRect(child: widget.child);
    return ClipRect(
      child: AnimatedBuilder(
        animation: _c,
        child: widget.child,
        builder: (_, c) {
          final t = Curves.easeInOut.transform(_c.value);
          return Transform.scale(scale: 1 + (widget.zoom - 1) * t, alignment: const Alignment(.2, -.1), child: c);
        },
      ),
    );
  }
}

/// 14 スライダーの点（PageView と組み合わせる）
class SdPageDots extends StatelessWidget {
  const SdPageDots({super.key, required this.controller, required this.count, this.color});
  final PageController controller;
  final int count;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final on = color ?? Theme.of(context).colorScheme.primary;
    return AnimatedBuilder(
      animation: controller,
      builder: (_, _) {
        final page = controller.hasClients && controller.position.hasContentDimensions ? (controller.page ?? 0) : controller.initialPage.toDouble();
        return Row(mainAxisSize: MainAxisSize.min, children: [
          for (var i = 0; i < count; i++)
            Builder(builder: (_) {
              final t = (1 - (page - i).abs()).clamp(0.0, 1.0);
              return Container(
                margin: const EdgeInsets.symmetric(horizontal: 3),
                width: 6 + 12 * t,
                height: 6,
                decoration: BoxDecoration(color: Color.lerp(on.withValues(alpha: .25), on, t), borderRadius: BorderRadius.circular(3)),
              );
            }),
        ]);
      },
    );
  }
}

/// 15 ページ遷移: Navigator.push(context, SdRoute(page)) で、少し上がりながらフェードして入る
class SdRoute<T> extends PageRouteBuilder<T> {
  SdRoute(Widget page, {super.settings})
      : super(
          transitionDuration: const Duration(milliseconds: 280),
          reverseTransitionDuration: const Duration(milliseconds: 220),
          pageBuilder: (_, _, _) => page,
          transitionsBuilder: (context, a, _, child) {
            if (_still(context)) return child;
            final t = CurvedAnimation(parent: a, curve: _ease, reverseCurve: Curves.easeIn);
            return FadeTransition(
              opacity: t,
              child: SlideTransition(position: Tween(begin: const Offset(0, .04), end: Offset.zero).animate(t), child: child),
            );
          },
        );
}

/// 16 ラインアニメーション: 折れ線（記録のグラフ・矢印）を描くように出す。points は 0〜1 の座標
class SdDrawLine extends StatelessWidget {
  const SdDrawLine({super.key, required this.points, this.color, this.width = 2.5, this.duration = const Duration(milliseconds: 1200), this.dot = true});
  final List<Offset> points;
  final Color? color;
  final double width;
  final Duration duration;
  final bool dot;

  @override
  Widget build(BuildContext context) {
    final c = color ?? Theme.of(context).colorScheme.primary;
    if (_still(context)) return CustomPaint(painter: _LinePainter(points, c, width, 1, dot), size: Size.infinite);
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: duration,
      curve: Curves.easeInOutCubic,
      builder: (_, t, _) => CustomPaint(painter: _LinePainter(points, c, width, t, dot), size: Size.infinite),
    );
  }
}

class _LinePainter extends CustomPainter {
  _LinePainter(this.points, this.color, this.width, this.t, this.dot);
  final List<Offset> points;
  final Color color;
  final double width, t;
  final bool dot;

  @override
  void paint(Canvas canvas, Size size) {
    if (points.length < 2) return;
    final path = Path()..moveTo(points.first.dx * size.width, points.first.dy * size.height);
    for (final p in points.skip(1)) {
      path.lineTo(p.dx * size.width, p.dy * size.height);
    }
    final paint = Paint()
      ..color = color
      ..strokeWidth = width
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;
    for (final m in path.computeMetrics()) {
      final len = m.length * t;
      canvas.drawPath(m.extractPath(0, len), paint);
      if (dot && t > 0) {
        final tip = m.getTangentForOffset(len)?.position;
        if (tip != null) canvas.drawCircle(tip, width * 1.6, Paint()..color = color);
      }
    }
  }

  @override
  bool shouldRepaint(_LinePainter o) => o.t != t || o.points != points || o.color != color;
}

// ───────────────────────────────────────────────────────────────
// 小さな部品（2枚目の画像「マイクロインタラクション」から、うちのアプリで使う物だけ）
// 使わない物: 決済・カート系、ライト/ダーク切り替え（着せ替えはアクセント色だけの方針）、
// 心拍・Face ID 風（測っていない物を測っているように見せない）
// ───────────────────────────────────────────────────────────────

/// Segmented: 日/週/月 などの切り替え。選んだ枠が横にすべる
class SdSegmented extends StatelessWidget {
  const SdSegmented({super.key, required this.labels, required this.index, required this.onChanged, this.color});
  final List<String> labels;
  final int index;
  final ValueChanged<int> onChanged;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    final on = color ?? cs.primary;
    return LayoutBuilder(builder: (context, box) {
      final w = box.maxWidth.isFinite ? box.maxWidth : labels.length * 88.0;
      final cell = (w - 8) / labels.length;
      return Container(
        width: w,
        height: 40,
        padding: const EdgeInsets.all(4),
        decoration: BoxDecoration(color: cs.onSurface.withValues(alpha: .06), borderRadius: BorderRadius.circular(12)),
        child: Stack(children: [
          AnimatedPositioned(
            duration: _still(context) ? Duration.zero : const Duration(milliseconds: 260),
            curve: _ease,
            left: cell * index,
            top: 0,
            bottom: 0,
            width: cell,
            child: DecoratedBox(decoration: BoxDecoration(color: on, borderRadius: BorderRadius.circular(9))),
          ),
          Row(children: [
            for (var i = 0; i < labels.length; i++)
              Expanded(
                child: Semantics(
                  button: true,
                  selected: i == index,
                  child: GestureDetector(
                    behavior: HitTestBehavior.opaque,
                    onTap: () {
                      if (i == index) return;
                      HapticFeedback.selectionClick();
                      onChanged(i);
                    },
                    child: Center(
                      child: AnimatedDefaultTextStyle(
                        duration: const Duration(milliseconds: 200),
                        style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600, color: i == index ? cs.onPrimary : cs.onSurface.withValues(alpha: .7)),
                        child: Text(labels[i]),
                      ),
                    ),
                  ),
                ),
              ),
          ]),
        ]),
      );
    });
  }
}

/// Like: ハートがぽんと弾む。count を渡すと数字も上下にすべって変わる
class SdLikeButton extends StatefulWidget {
  const SdLikeButton({super.key, required this.liked, required this.onChanged, this.count, this.color = const Color(0xFFFF6B8B), this.size = 26});
  final bool liked;
  final ValueChanged<bool> onChanged;
  final int? count;
  final Color color;
  final double size;
  @override
  State<SdLikeButton> createState() => _SdLikeButtonState();
}

class _SdLikeButtonState extends State<SdLikeButton> with SingleTickerProviderStateMixin {
  late final AnimationController _c;

  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 420), value: 1);
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final muted = Theme.of(context).colorScheme.onSurface.withValues(alpha: .5);
    return Semantics(
      button: true,
      toggled: widget.liked,
      child: GestureDetector(
        behavior: HitTestBehavior.opaque,
        onTap: () {
          HapticFeedback.lightImpact();
          if (!widget.liked && !_still(context)) _c.forward(from: 0);
          widget.onChanged(!widget.liked);
        },
        child: Padding(
          padding: const EdgeInsets.all(6),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            AnimatedBuilder(
              animation: _c,
              builder: (_, _) {
                final t = _c.value;
                final s = t < .4 ? 1 - .25 * (t / .4) : .75 + .25 * Curves.elasticOut.transform((t - .4) / .6);
                return Transform.scale(
                  scale: s,
                  child: Icon(widget.liked ? Icons.favorite_rounded : Icons.favorite_border_rounded, color: widget.liked ? widget.color : muted, size: widget.size),
                );
              },
            ),
            if (widget.count != null) ...[
              const SizedBox(width: 6),
              _SdRollingNumber(widget.count!),
            ],
          ]),
        ),
      ),
    );
  }
}

class _SdRollingNumber extends StatelessWidget {
  const _SdRollingNumber(this.n);
  final int n;
  @override
  Widget build(BuildContext context) {
    final style = DefaultTextStyle.of(context).style.copyWith(fontWeight: FontWeight.w600, fontFeatures: const [FontFeature.tabularFigures()]);
    if (_still(context)) return Text('$n', style: style);
    return AnimatedSwitcher(
      duration: const Duration(milliseconds: 220),
      transitionBuilder: (c, a) => ClipRect(
        child: SlideTransition(
          position: Tween(begin: Offset(0, (c.key as ValueKey<int>).value == n ? .6 : -.6), end: Offset.zero).animate(a),
          child: FadeTransition(opacity: a, child: c),
        ),
      ),
      child: Text('$n', key: ValueKey(n), style: style),
    );
  }
}

/// Toast: 「保存しました」を下から出して2秒で消す。sdToast(context, '保存しました')
void sdToast(BuildContext context, String message, {IconData icon = Icons.check_rounded, Duration stay = const Duration(seconds: 2)}) {
  final overlay = Overlay.maybeOf(context, rootOverlay: true);
  if (overlay == null) return;
  final still = _still(context);
  final cs = Theme.of(context).colorScheme;
  late OverlayEntry e;
  final show = ValueNotifier(false);
  e = OverlayEntry(
    builder: (ctx) => Positioned(
      left: 24,
      right: 24,
      bottom: MediaQuery.of(ctx).padding.bottom + 32,
      child: IgnorePointer(
        child: Center(
          child: ValueListenableBuilder<bool>(
            valueListenable: show,
            builder: (_, v, child) => AnimatedSlide(
              offset: v ? Offset.zero : const Offset(0, .6),
              duration: still ? Duration.zero : const Duration(milliseconds: 280),
              curve: _ease,
              child: AnimatedOpacity(opacity: v ? 1 : 0, duration: const Duration(milliseconds: 200), child: child),
            ),
            child: Material(
              color: cs.inverseSurface,
              borderRadius: BorderRadius.circular(24),
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 12),
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  Icon(icon, size: 18, color: cs.onInverseSurface),
                  const SizedBox(width: 8),
                  Flexible(child: Text(message, style: TextStyle(color: cs.onInverseSurface, fontSize: 14, fontWeight: FontWeight.w600))),
                ]),
              ),
            ),
          ),
        ),
      ),
    ),
  );
  overlay.insert(e);
  SemanticsService.sendAnnouncement(View.of(context), message, Directionality.of(context));
  WidgetsBinding.instance.addPostFrameCallback((_) => show.value = true);
  Timer(stay, () {
    show.value = false;
    // remove の後は Overlay が片付けるまで show を使うので、dispose はしない（参照が切れれば消える）
    Timer(const Duration(milliseconds: 300), e.remove);
  });
}

/// Upload の完了: 丸が出てからチェックが描かれる（保存・記録完了の合図）
class SdCheckDone extends StatelessWidget {
  const SdCheckDone({super.key, this.size = 64, this.color});
  final double size;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final c = color ?? Theme.of(context).colorScheme.primary;
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: _still(context) ? 1 : 0, end: 1),
      duration: const Duration(milliseconds: 700),
      builder: (_, t, _) {
        final circle = Curves.easeOutBack.transform((t / .45).clamp(0.0, 1.0));
        final tick = Curves.easeOut.transform(((t - .35) / .65).clamp(0.0, 1.0));
        return Transform.scale(
          scale: circle,
          child: Container(
            width: size,
            height: size,
            decoration: BoxDecoration(color: c.withValues(alpha: .16), shape: BoxShape.circle),
            child: CustomPaint(painter: _TickPainter(tick, c)),
          ),
        );
      },
    );
  }
}

class _TickPainter extends CustomPainter {
  _TickPainter(this.t, this.color);
  final double t;
  final Color color;
  @override
  void paint(Canvas canvas, Size s) {
    final p = Path()
      ..moveTo(s.width * .3, s.height * .52)
      ..lineTo(s.width * .45, s.height * .66)
      ..lineTo(s.width * .72, s.height * .38);
    final paint = Paint()
      ..color = color
      ..strokeWidth = s.width * .07
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;
    for (final m in p.computeMetrics()) {
      canvas.drawPath(m.extractPath(0, m.length * t), paint);
    }
  }

  @override
  bool shouldRepaint(_TickPainter o) => o.t != t;
}

/// Breath Orb / Breath Rings: 呼吸のガイド。吸う4秒・吐く6秒（変更可）。瞑想・緊張・睡眠系に
class SdBreathOrb extends StatefulWidget {
  const SdBreathOrb({super.key, this.size = 200, this.inhale = const Duration(seconds: 4), this.exhale = const Duration(seconds: 6), this.color, this.showLabel = true});
  final double size;
  final Duration inhale, exhale;
  final Color? color;
  final bool showLabel;
  @override
  State<SdBreathOrb> createState() => _SdBreathOrbState();
}

class _SdBreathOrbState extends State<SdBreathOrb> with SingleTickerProviderStateMixin {
  late final AnimationController _c;

  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: widget.inhale + widget.exhale)..repeat();
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.color ?? Theme.of(context).colorScheme.primary;
    final split = widget.inhale.inMilliseconds / (widget.inhale + widget.exhale).inMilliseconds;
    return AnimatedBuilder(
      animation: _c,
      builder: (context, _) {
        final v = _c.value;
        final inhaling = v < split;
        final t = inhaling ? Curves.easeInOut.transform(v / split) : 1 - Curves.easeInOut.transform((v - split) / (1 - split));
        // 動かさない設定でも呼吸の合図は要るので、大きさは変えず文字と濃さで伝える
        final scale = _still(context) ? 1.0 : .55 + .45 * t;
        return SizedBox(
          width: widget.size,
          height: widget.size,
          child: Stack(alignment: Alignment.center, children: [
            for (final r in [1.0, .82])
              Container(
                width: widget.size * r * scale,
                height: widget.size * r * scale,
                decoration: BoxDecoration(shape: BoxShape.circle, border: Border.all(color: c.withValues(alpha: .18 + .12 * t), width: 1.5)),
              ),
            Container(
              width: widget.size * .6 * scale,
              height: widget.size * .6 * scale,
              decoration: BoxDecoration(shape: BoxShape.circle, color: c.withValues(alpha: _still(context) ? .35 + .5 * t : .85)),
            ),
            if (widget.showLabel)
              Text(inhaling ? '吸う' : '吐く', style: TextStyle(color: Theme.of(context).colorScheme.onPrimary, fontSize: 18, fontWeight: FontWeight.w700)),
          ]),
        );
      },
    );
  }
}

/// Pulse Dots / Ring Dots: 読み込み中の3つの点（くるくる回る輪より待たされ感が少ない）
class SdPulseDots extends StatefulWidget {
  const SdPulseDots({super.key, this.color, this.size = 8});
  final Color? color;
  final double size;
  @override
  State<SdPulseDots> createState() => _SdPulseDotsState();
}

class _SdPulseDotsState extends State<SdPulseDots> with SingleTickerProviderStateMixin {
  late final AnimationController _c;

  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 1100))..repeat();
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.color ?? Theme.of(context).colorScheme.primary;
    return Semantics(
      label: '読み込み中',
      child: AnimatedBuilder(
        animation: _c,
        builder: (context, _) => Row(mainAxisSize: MainAxisSize.min, children: [
          for (var i = 0; i < 3; i++)
            Builder(builder: (context) {
              final p = ((_c.value - i * .15) % 1.0);
              final t = _still(context) ? .6 : math.max(0.0, math.sin(p * math.pi * 2)) ;
              return Padding(
                padding: EdgeInsets.symmetric(horizontal: widget.size * .4),
                child: Transform.scale(
                  scale: .7 + .4 * t,
                  child: Container(width: widget.size, height: widget.size, decoration: BoxDecoration(color: c.withValues(alpha: .35 + .65 * t), shape: BoxShape.circle)),
                ),
              );
            }),
        ]),
      ),
    );
  }
}

/// Step Track: 何段目まで進んだか（初回設定・クイズ・手順）。今の段の点が伸びる
class SdStepTrack extends StatelessWidget {
  const SdStepTrack({super.key, required this.total, required this.current, this.color});
  final int total, current;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final c = color ?? Theme.of(context).colorScheme.primary;
    final d = _still(context) ? Duration.zero : const Duration(milliseconds: 300);
    return Semantics(
      label: '${current + 1} / $total',
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        for (var i = 0; i < total; i++)
          AnimatedContainer(
            duration: d,
            curve: _ease,
            margin: const EdgeInsets.symmetric(horizontal: 3),
            width: i == current ? 22 : 8,
            height: 8,
            decoration: BoxDecoration(color: i <= current ? c : c.withValues(alpha: .2), borderRadius: BorderRadius.circular(4)),
          ),
      ]),
    );
  }
}

/// Star Rating: 星をタップすると左から順に弾む（自己評価・満足度）
class SdStarRating extends StatelessWidget {
  const SdStarRating({super.key, required this.value, required this.onChanged, this.max = 5, this.size = 32, this.color = const Color(0xFFFFC53D)});
  final int value, max;
  final ValueChanged<int> onChanged;
  final double size;
  final Color color;

  @override
  Widget build(BuildContext context) {
    final off = Theme.of(context).colorScheme.onSurface.withValues(alpha: .25);
    return Row(mainAxisSize: MainAxisSize.min, children: [
      for (var i = 1; i <= max; i++)
        Semantics(
          button: true,
          label: '$i / $max',
          selected: i == value,
          child: GestureDetector(
            behavior: HitTestBehavior.opaque,
            onTap: () {
              HapticFeedback.selectionClick();
              onChanged(i);
            },
            child: Padding(
              padding: const EdgeInsets.all(3),
              child: TweenAnimationBuilder<double>(
                key: ValueKey('$i-${i <= value}'),
                tween: Tween(begin: _still(context) || i > value ? 1 : .4, end: 1),
                duration: Duration(milliseconds: 300 + 60 * i),
                curve: Curves.elasticOut,
                builder: (_, s, _) => Transform.scale(scale: s, child: Icon(i <= value ? Icons.star_rounded : Icons.star_outline_rounded, size: size, color: i <= value ? color : off)),
              ),
            ),
          ),
        ),
    ]);
  }
}

/// Quantity: − 数字 ＋。数字は上下にすべって変わる（回数・杯数・ページ数）
class SdStepper extends StatelessWidget {
  const SdStepper({super.key, required this.value, required this.onChanged, this.min = 0, this.max = 999, this.unit});
  final int value, min, max;
  final ValueChanged<int> onChanged;
  final String? unit;

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    Widget btn(IconData i, String label, int next, bool enabled) => Semantics(
          button: true,
          label: label,
          child: SdPressable(
            onTap: enabled ? () => onChanged(next) : null,
            child: AnimatedOpacity(
              opacity: enabled ? 1 : .35,
              duration: const Duration(milliseconds: 150),
              child: Container(width: 40, height: 40, decoration: BoxDecoration(color: cs.onSurface.withValues(alpha: .08), shape: BoxShape.circle), child: Icon(i, size: 20)),
            ),
          ),
        );
    return Container(
      padding: const EdgeInsets.all(4),
      decoration: BoxDecoration(color: cs.onSurface.withValues(alpha: .05), borderRadius: BorderRadius.circular(28)),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        btn(Icons.remove_rounded, '減らす', value - 1, value > min),
        SizedBox(
          width: 64,
          child: Center(
            child: DefaultTextStyle.merge(
              style: const TextStyle(fontSize: 20),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                _SdRollingNumber(value),
                if (unit != null) Text(unit!, style: TextStyle(fontSize: 13, color: cs.onSurface.withValues(alpha: .6))),
              ]),
            ),
          ),
        ),
        btn(Icons.add_rounded, '増やす', value + 1, value < max),
      ]),
    );
  }
}

/// Tilt Card: 指（Macはマウス）の位置にあわせてカードが少し傾く。図鑑・コレクションのカードに
class SdTiltCard extends StatefulWidget {
  const SdTiltCard({super.key, required this.child, this.maxTilt = .12});
  final Widget child;
  final double maxTilt;
  @override
  State<SdTiltCard> createState() => _SdTiltCardState();
}

class _SdTiltCardState extends State<SdTiltCard> {
  Offset _p = Offset.zero; // -1〜1

  void _set(Offset local, Size size) => setState(() => _p = Offset((local.dx / size.width) * 2 - 1, (local.dy / size.height) * 2 - 1));

  @override
  Widget build(BuildContext context) {
    if (_still(context)) return widget.child;
    return LayoutBuilder(builder: (context, box) {
      final size = Size(box.maxWidth.isFinite ? box.maxWidth : 300, box.maxHeight.isFinite ? box.maxHeight : 300);
      return MouseRegion(
        onHover: (e) => _set(e.localPosition, size),
        onExit: (_) => setState(() => _p = Offset.zero),
        child: GestureDetector(
          onPanUpdate: (d) => _set(d.localPosition, size),
          onPanEnd: (_) => setState(() => _p = Offset.zero),
          onPanCancel: () => setState(() => _p = Offset.zero),
          child: TweenAnimationBuilder<Offset>(
            tween: Tween(end: _p),
            duration: const Duration(milliseconds: 180),
            builder: (_, p, c) => Transform(
              alignment: Alignment.center,
              transform: Matrix4.identity()
                ..setEntry(3, 2, .0012)
                ..rotateX(-p.dy * widget.maxTilt)
                ..rotateY(p.dx * widget.maxTilt),
              child: c,
            ),
            child: widget.child,
          ),
        ),
      );
    });
  }
}
