// Made by MASH App and Website Builder. These are your files now: change them freely.
import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';

import '../data/server.dart';
import '../data/words.dart';
import '../routes.dart';
import 'theme.dart';

// ---- moving around ---------------------------------------------------------

/// Start again with this screen: nothing behind it. For sign in, sign out and finished flows.
void enter(BuildContext context, String to) {
  tab.value = math.max(0, tabs.indexOf(to));
  Navigator.of(context).pushAndRemoveUntil(routeTo(to), (_) => false);
}

Future<void> go(BuildContext context, String? to) async {
  if (to == null) return;
  final nav = Navigator.of(context);
  if (RegExp(r'^(https?://|mailto:|tel:)').hasMatch(to)) {
    final say = ScaffoldMessenger.of(context);
    var ok = false;
    try {
      ok = await launchUrl(Uri.parse(to), mode: LaunchMode.externalApplication);
    } catch (_) {}
    if (!ok) say.showSnackBar(SnackBar(content: Text(words['fail']!)));
  } else if (to == 'back') {
    nav.canPop() ? nav.pop() : enter(context, start);
  } else if (to == start) {
    enter(context, to);
  } else if (tabs.contains(to)) {
    if (shellOpen) {
      tab.value = tabs.indexOf(to);
      nav.popUntil((r) => r.isFirst);
    } else {
      enter(context, to);
    }
  } else {
    nav.push(routeTo(to));
  }
}

// ---- small parts -----------------------------------------------------------

enum Kind { main, soft, plain, line }

class Button extends StatelessWidget {
  const Button({super.key, required this.label, this.onPressed, this.to, this.kind = Kind.main, this.icon, this.busy = false, this.enabled = true});
  final String label;
  final VoidCallback? onPressed;
  final String? to;
  final Kind kind;
  final IconData? icon;
  final bool busy, enabled;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    final (back, front) = switch (kind) { Kind.main => (c.brand, c.onBrand), Kind.soft => (c.soft, c.onSoft), Kind.plain => (Colors.transparent, c.link), Kind.line => (Colors.transparent, c.text) };
    final style = ButtonStyle(
      minimumSize: const WidgetStatePropertyAll(Size(64, 50)),
      padding: WidgetStatePropertyAll(EdgeInsets.symmetric(horizontal: kind == Kind.plain ? 8 : 20, vertical: 12)),
      elevation: const WidgetStatePropertyAll(0),
      backgroundColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.disabled) ? c.surface : back),
      foregroundColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.disabled) ? c.muted : front),
      textStyle: WidgetStatePropertyAll(Kit.label),
      shape: WidgetStatePropertyAll(RoundedRectangleBorder(borderRadius: BorderRadius.circular(Kit.control), side: kind == Kind.line ? BorderSide(color: c.edge, width: math.max(1, Kit.border)) : BorderSide.none)),
    );
    final lead = busy ? SizedBox.square(dimension: 20, child: CircularProgressIndicator(strokeWidth: 2.5, color: c.muted)) : icon == null ? null : Icon(icon, size: 22);
    return TextButton(
      style: style,
      onPressed: !enabled || busy ? null : onPressed ?? () => go(context, to),
      child: Row(mainAxisSize: MainAxisSize.min, mainAxisAlignment: MainAxisAlignment.center, children: [
        if (lead != null) ...[lead, const SizedBox(width: 8)],
        Flexible(child: Text(label, textAlign: TextAlign.center)),
      ]),
    );
  }
}

class Pic extends StatelessWidget {
  const Pic({super.key, this.image, this.alt, this.icon, this.radius});
  final String? image, alt;
  final IconData? icon;
  final double? radius;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    final empty = Center(child: Icon(icon ?? Icons.image_rounded, size: 32, color: c.onSoft));
    return ClipRRect(
      borderRadius: BorderRadius.circular(radius ?? Kit.card),
      child: ColoredBox(
        color: c.soft,
        child: SizedBox.expand(
          child: image == null
              ? empty
              : Image.asset('assets/pictures/$image', fit: BoxFit.cover, semanticLabel: alt, excludeFromSemantics: alt == null, errorBuilder: (_, __, ___) => empty),
        ),
      ),
    );
  }
}

class Block extends StatelessWidget {
  const Block({super.key, this.title, required this.child});
  final String? title;
  final Widget child;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: 26),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          if (title != null) Padding(padding: const EdgeInsets.only(bottom: 14), child: Semantics(header: true, child: Text(title!, style: Kit.h2))),
          child,
        ]),
      );
}

class Panel extends StatelessWidget {
  const Panel({super.key, required this.child, this.best = false, this.line = false});
  final Widget child;
  final bool best, line;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    final width = best ? 2.0 : line ? math.max(1.0, Kit.border) : Kit.border;
    return Material(
      color: c.raised,
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Kit.card), side: width > 0 ? BorderSide(color: best ? c.brand : c.line, width: width) : BorderSide.none),
      child: child,
    );
  }
}

Widget _lines(BuildContext context, List<Widget> rows) {
  final line = Kit.of(context).line;
  return Panel(child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
    for (final (n, r) in rows.indexed) ...[if (n > 0) Divider(height: 1, thickness: 1, color: line), r],
  ]));
}

enum Tone { info, good, warn, bad }

(Color, Color) _tone(Kit c, Tone t) => switch (t) { Tone.info => (c.soft, c.onSoft), Tone.good => (c.goodSoft, c.onGoodSoft), Tone.warn => (c.warnSoft, c.onWarnSoft), Tone.bad => (c.badSoft, c.onBadSoft) };

class Note extends StatelessWidget {
  const Note(this.text, this.tone, {super.key});
  final String text;
  final Tone tone;

  @override
  Widget build(BuildContext context) {
    final (back, front) = _tone(Kit.of(context), tone);
    return Semantics(
      liveRegion: true,
      child: Container(margin: const EdgeInsets.only(top: 16), padding: const EdgeInsets.all(16), decoration: BoxDecoration(color: back, borderRadius: BorderRadius.circular(Kit.control)), child: Text(text, style: Kit.label.copyWith(color: front))),
    );
  }
}

// ---- a whole screen --------------------------------------------------------

/// big: the title of a tab. full: one hero that fills the screen.
class Page extends StatelessWidget {
  const Page({super.key, required this.title, this.big = false, this.full = false, this.modal = false, required this.children});
  final String title;
  final bool big, full, modal;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    final back = Navigator.of(context).canPop();
    return Scaffold(
      appBar: big || (full && !back)
          ? null
          : AppBar(
              title: full ? null : Text(title),
              leading: !back ? null : IconButton(tooltip: words[modal ? 'close' : 'back'], icon: Icon(modal ? Icons.close_rounded : Icons.adaptive.arrow_back), onPressed: () => go(context, 'back')),
            ),
      body: SafeArea(
        child: LayoutBuilder(builder: (context, room) {
          return SingleChildScrollView(
            keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag,
            child: Center(
              child: ConstrainedBox(
                constraints: BoxConstraints(maxWidth: 760, minHeight: full ? room.maxHeight : 0),
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(20, 8, 20, 32),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisAlignment: full ? MainAxisAlignment.end : MainAxisAlignment.start, children: [
                    if (big) Padding(padding: const EdgeInsets.only(top: 8), child: Semantics(header: true, child: Text(title, style: Kit.h1))),
                    ...children,
                  ]),
                ),
              ),
            ),
          );
        }),
      ),
    );
  }
}

// ---- blocks ----------------------------------------------------------------

class Item {
  const Item({required this.title, this.text, this.meta, this.price, this.tag, this.icon, this.image, this.alt, this.to});
  final String title;
  final String? text, meta, price, tag, image, alt, to;
  final IconData? icon;
  String get all => [title, text, price, meta, tag].whereType<String>().join(', ');
}

class HeroBlock extends StatelessWidget {
  const HeroBlock({super.key, required this.title, this.text, this.button, this.to, this.button2, this.to2, this.image, this.alt});
  final String title;
  final String? text, button, to, button2, to2, image, alt;

  @override
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
        if (image != null) Padding(padding: const EdgeInsets.only(top: 8, bottom: 26), child: SizedBox(height: math.max(220, MediaQuery.sizeOf(context).height * .46), child: Pic(image: image, alt: alt))),
        Semantics(header: true, child: Text(title, style: Kit.big)),
        if (text != null) Padding(padding: const EdgeInsets.only(top: 8), child: Text(text!, style: Kit.body.copyWith(color: Kit.of(context).muted))),
        const SizedBox(height: 26),
        if (button != null) Button(label: button!, to: to),
        if (button2 != null) Padding(padding: const EdgeInsets.only(top: 10), child: Button(label: button2!, to: to2, kind: Kind.line)),
      ]);
}

class Words extends StatelessWidget {
  const Words({super.key, this.title, required this.text});
  final String? title;
  final String text;

  @override
  Widget build(BuildContext context) => Block(title: title, child: Text(text, style: Kit.body));
}

class Action_ extends StatelessWidget {
  const Action_({super.key, required this.label, required this.to, this.kind = Kind.main, this.icon});
  final String label, to;
  final Kind kind;
  final IconData? icon;

  @override
  Widget build(BuildContext context) => Block(child: Button(label: label, to: to, kind: kind, icon: icon));
}

class TagChip extends StatelessWidget {
  const TagChip(this.text, {super.key});
  final String text;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Container(padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 3), decoration: BoxDecoration(color: c.accent, borderRadius: BorderRadius.circular(math.min(Kit.control, 20))), child: Text(text, style: Kit.tiny.copyWith(color: c.onAccent)));
  }
}

/// A search field over a list. Works without a server.
class Found extends StatefulWidget {
  const Found({super.key, this.title, required this.items, this.search, this.empty, required this.show});
  final String? title, search, empty;
  final List<Item> items;
  final Widget Function(List<Item>) show;

  @override
  State<Found> createState() => _FoundState();
}

class _FoundState extends State<Found> {
  String q = '';

  @override
  Widget build(BuildContext context) {
    final shown = widget.items.where((i) => i.all.toLowerCase().contains(q.trim().toLowerCase())).toList();
    return Block(
      title: widget.title,
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        if (widget.search != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 16),
            child: TextField(onChanged: (v) => setState(() => q = v), textInputAction: TextInputAction.search, style: Kit.body, decoration: InputDecoration(hintText: widget.search, prefixIcon: const Icon(Icons.search_rounded))),
          ),
        shown.isEmpty ? Text(widget.empty ?? words['none']!, style: Kit.body.copyWith(color: Kit.of(context).muted)) : widget.show(shown),
      ]),
    );
  }
}

/// For more than about 50 rows use ListView.builder, so the phone only draws what is visible.
class Rows extends StatelessWidget {
  const Rows({super.key, this.title, required this.items, this.search, this.empty});
  final String? title, search, empty;
  final List<Item> items;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Found(title: title, items: items, search: search, empty: empty, show: (shown) => _lines(context, [
      for (final i in shown)
        Semantics(
          button: i.to != null, label: i.all, excludeSemantics: true, onTap: i.to == null ? null : () => go(context, i.to),
          child: InkWell(
            onTap: i.to == null ? null : () => go(context, i.to),
            child: ConstrainedBox(
              constraints: const BoxConstraints(minHeight: 60),
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                child: Row(children: [
                  if (i.image != null) ...[SizedBox.square(dimension: 56, child: Pic(image: i.image, radius: Kit.card * .6)), const SizedBox(width: 14)]
                  else if (i.icon != null) ...[Icon(i.icon, color: c.link), const SizedBox(width: 14)],
                  Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(i.title, style: Kit.h3), if (i.text != null) Text(i.text!, style: Kit.small.copyWith(color: c.muted))])),
                  if (i.price != null || i.meta != null || i.tag != null)
                    Padding(padding: const EdgeInsets.only(left: 10), child: Column(crossAxisAlignment: CrossAxisAlignment.end, children: [
                      if (i.price != null) Text(i.price!, style: Kit.label), if (i.meta != null) Text(i.meta!, style: Kit.small.copyWith(color: c.muted)), if (i.tag != null) TagChip(i.tag!),
                    ])),
                  if (i.to != null) Icon(Icons.chevron_right_rounded, size: 20, color: c.muted),
                ]),
              ),
            ),
          ),
        ),
    ]));
  }
}

enum Look { wide, tall, row }

class Cards extends StatelessWidget {
  const Cards({super.key, this.title, required this.items, this.search, this.empty, this.look = Look.wide});
  final String? title, search, empty;
  final List<Item> items;
  final Look look;

  Widget _card(BuildContext context, Item i, double width) {
    final c = Kit.of(context);
    return SizedBox(
      width: width,
      child: Semantics(
        button: i.to != null, label: i.all, excludeSemantics: true, onTap: i.to == null ? null : () => go(context, i.to),
        child: Panel(
          child: InkWell(
            onTap: i.to == null ? null : () => go(context, i.to),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              AspectRatio(aspectRatio: look == Look.tall ? 4 / 5 : 4 / 3, child: Stack(fit: StackFit.expand, children: [
                Pic(image: i.image, icon: i.icon, radius: 0),
                if (i.tag != null) Align(alignment: AlignmentDirectional.topStart, child: Padding(padding: const EdgeInsets.all(10), child: TagChip(i.tag!))),
              ])),
              Padding(padding: const EdgeInsets.all(14), child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                Text(i.title, style: Kit.h3),
                if (i.text != null) Text(i.text!, style: Kit.small.copyWith(color: c.muted)),
                if (i.price != null || i.meta != null)
                  Padding(padding: const EdgeInsets.only(top: 6), child: Wrap(spacing: 8, alignment: WrapAlignment.spaceBetween, children: [
                    if (i.price != null) Text(i.price!, style: Kit.label), if (i.meta != null) Text(i.meta!, style: Kit.small.copyWith(color: c.muted)),
                  ])),
              ])),
            ]),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) => Found(title: title, items: items, search: search, empty: empty, show: (shown) => LayoutBuilder(builder: (context, room) {
        if (look == Look.row) {
          return SingleChildScrollView(
            scrollDirection: Axis.horizontal, clipBehavior: Clip.none,
            child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [for (final (n, i) in shown.indexed) Padding(padding: EdgeInsetsDirectional.only(start: n == 0 ? 0 : 14), child: _card(context, i, math.min(228, room.maxWidth * .7)))]),
          );
        }
        final across = math.max(2, room.maxWidth ~/ 220);
        final one = (room.maxWidth - 14 * (across - 1)) / across - .01;
        return Wrap(spacing: 14, runSpacing: 14, children: [for (final i in shown) _card(context, i, one)]);
      }));
}

class Steps extends StatelessWidget {
  const Steps({super.key, this.title, required this.items});
  final String? title;
  final List<Item> items;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Block(title: title, child: Column(children: [
      for (final (n, i) in items.indexed)
        Padding(padding: const EdgeInsets.only(bottom: 22), child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          SizedBox(width: 36, child: Text('${n + 1}', style: Kit.h2.copyWith(color: c.link))),
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(i.title, style: Kit.h3), if (i.text != null) Text(i.text!, style: Kit.body.copyWith(color: c.muted))])),
        ])),
    ]));
  }
}

class Stats extends StatelessWidget {
  const Stats({super.key, this.title, required this.items});
  final String? title;
  final List<(String, String)> items;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Block(title: title, child: LayoutBuilder(builder: (_, room) => Wrap(spacing: 10, runSpacing: 10, children: [
      for (final (value, label) in items)
        Semantics(label: '$label: $value', excludeSemantics: true, child: Container(
          width: (room.maxWidth - 10) / 2 - .01, padding: const EdgeInsets.all(16), decoration: BoxDecoration(color: c.surface, borderRadius: BorderRadius.circular(Kit.card)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(value, style: Kit.h1), Text(label, style: Kit.small.copyWith(color: c.muted))]),
        )),
    ])));
  }
}

class Chart extends StatelessWidget {
  const Chart({super.key, this.title, this.unit = '', required this.items});
  final String? title;
  final String unit;
  final List<(String, num)> items;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    final top = items.fold<num>(0, (m, i) => math.max(m, i.$2));
    String say(num v) => '$v${unit.length > 1 ? ' ' : ''}$unit';
    return Block(title: title, child: Panel(child: Padding(padding: const EdgeInsets.all(16), child: Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
      for (final (label, value) in items)
        Expanded(child: Semantics(label: '$label: ${say(value)}', excludeSemantics: true, child: Padding(padding: const EdgeInsets.symmetric(horizontal: 4), child: Column(mainAxisSize: MainAxisSize.min, children: [
          FittedBox(child: Text(say(value), style: Kit.tiny)), const SizedBox(height: 6),
          Container(height: math.max(3, top > 0 ? 130 * math.max(0, value) / top : 3).toDouble(), decoration: BoxDecoration(color: c.link, borderRadius: BorderRadius.vertical(top: Radius.circular(math.min(8, Kit.control))))), const SizedBox(height: 6),
          Text(label, maxLines: 1, overflow: TextOverflow.ellipsis, style: Kit.tiny.copyWith(color: c.muted)),
        ])))),
    ]))));
  }
}

// ---- forms -----------------------------------------------------------------

enum Type { text, email, tel, number, date, time, password, long, choice, check }

class Field {
  const Field(this.name, this.label, {this.type = Type.text, this.required = false, this.hint, this.options = const [], this.auto});
  final String name, label;
  final Type type;
  final bool required;
  final String? hint, auto;
  final List<String> options;
}

String? _wrong(Field f, String v) {
  if (f.required && v.trim().isEmpty) return words[f.type == Type.check ? 'tick' : 'need'];
  if (v.isNotEmpty && f.type == Type.email && !RegExp(r'^\S+@\S+\.\S+$').hasMatch(v.trim())) return words['email'];
  if (v.isNotEmpty && f.auto == AutofillHints.newPassword && v.length < 10) return words['short'];
  return null;
}

class FormBox extends StatefulWidget {
  const FormBox({super.key, required this.fields, required this.button, required this.onSend, this.below});
  final List<Field> fields;
  final String button;
  final Widget? below;
  final Future<(String, Tone)?> Function(Map<String, String>) onSend;

  @override
  State<FormBox> createState() => _FormBoxState();
}

class _FormBoxState extends State<FormBox> {
  late final boxes = {for (final f in widget.fields) f.name: TextEditingController()};
  late final focus = {for (final f in widget.fields) f.name: FocusNode()};
  Map<String, String?> bad = {};
  bool see = false, busy = false;
  (String, Tone)? note;

  @override
  void dispose() {
    for (final b in boxes.values) { b.dispose(); }
    for (final f in focus.values) { f.dispose(); }
    super.dispose();
  }

  Future<void> submit() async {
    final found = {for (final f in widget.fields) f.name: _wrong(f, boxes[f.name]!.text)};
    final first = widget.fields.where((f) => found[f.name] != null).firstOrNull;
    setState(() { bad = found; note = null; });
    if (first != null) return focus[first.name]!.requestFocus();
    setState(() => busy = true);
    (String, Tone)? said;
    try {
      said = await widget.onSend({for (final e in boxes.entries) e.key: e.value.text});
      if (said?.$2 == Tone.good) { for (final b in boxes.values) { b.clear(); } }
    } catch (_) {
      said = (words['fail']!, Tone.bad);
    }
    if (mounted) setState(() { busy = false; note = said; });
  }

  void put(String name, String v) => setState(() { boxes[name]!.text = v; bad = {...bad, name: null}; });

  Widget field(BuildContext context, Field f) {
    final c = Kit.of(context);
    final err = bad[f.name];
    if (f.type == Type.check) {
      return CheckboxListTile(
        value: boxes[f.name]!.text.isNotEmpty, onChanged: (v) => put(f.name, v == true ? 'yes' : ''), focusNode: focus[f.name], isError: err != null,
        title: Text(f.label, style: Kit.body), subtitle: err == null ? null : Text(err, style: Kit.small.copyWith(color: c.bad)),
        controlAffinity: ListTileControlAffinity.leading, contentPadding: EdgeInsets.zero,
      );
    }
    final last = f == widget.fields.last || f.type == Type.long;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Text(f.required ? f.label : '${f.label} (${words['optional']})', style: Kit.label),
      if (f.hint != null) Text(f.hint!, style: Kit.small.copyWith(color: c.muted)),
      const SizedBox(height: 6),
      if (f.type == Type.choice) ...[
        Choices(name: f.label, options: f.options, value: boxes[f.name]!.text, onChanged: (v) => put(f.name, v)),
        if (err != null) Padding(padding: const EdgeInsets.only(top: 6), child: Text(err, style: Kit.small.copyWith(color: c.bad))),
      ] else
        Semantics(
          label: f.label,
          child: TextField(
            controller: boxes[f.name], focusNode: focus[f.name], style: Kit.body, maxLines: f.type == Type.long ? 5 : 1, obscureText: f.type == Type.password && !see,
            autocorrect: f.type == Type.text || f.type == Type.long,
            onChanged: (_) { if (err != null) setState(() => bad = {...bad, f.name: null}); },
            onSubmitted: f.type == Type.long ? null : (_) { if (last) submit(); },
            textInputAction: f.type == Type.long ? TextInputAction.newline : last ? TextInputAction.done : TextInputAction.next,
            autofillHints: f.auto != null ? [f.auto!] : f.type == Type.email ? const [AutofillHints.email] : f.type == Type.tel ? const [AutofillHints.telephoneNumber] : null,
            keyboardType: switch (f.type) { Type.email => TextInputType.emailAddress, Type.tel => TextInputType.phone, Type.number => const TextInputType.numberWithOptions(decimal: true), Type.date || Type.time => TextInputType.datetime, Type.long => TextInputType.multiline, _ => null },
            inputFormatters: f.type == Type.tel ? [FilteringTextInputFormatter.allow(RegExp(r'[\d+() -]'))] : null,
            decoration: InputDecoration(
              errorText: err, errorMaxLines: 3, hintText: switch (f.type) { Type.date => 'YYYY-MM-DD', Type.time => 'HH:MM', _ => null },
              suffixIcon: f.type == Type.password ? IconButton(tooltip: words['show'], icon: Icon(see ? Icons.visibility_off_rounded : Icons.visibility_rounded), onPressed: () => setState(() => see = !see)) : null,
            ),
          ),
        ),
    ]);
  }

  @override
  Widget build(BuildContext context) => AutofillGroup(
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          for (final f in widget.fields) Padding(padding: const EdgeInsets.only(bottom: 18), child: field(context, f)),
          if (widget.below != null) widget.below!,
          Button(label: widget.button, onPressed: submit, busy: busy),
          if (note != null) Note(note!.$1, note!.$2),
        ]),
      );
}

class Choices extends StatelessWidget {
  const Choices({super.key, required this.name, required this.options, required this.value, required this.onChanged});
  final String name, value;
  final List<String> options;
  final ValueChanged<String> onChanged;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Wrap(spacing: 10, runSpacing: 10, children: [
      for (final o in options)
        Semantics(
          inMutuallyExclusiveGroup: true, checked: o == value, label: '$name: $o', excludeSemantics: true, onTap: () => onChanged(o),
          child: Material(
            color: o == value ? c.brand : c.raised,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Kit.control), side: BorderSide(color: o == value ? c.brand : c.edge)),
            clipBehavior: Clip.antiAlias,
            child: InkWell(
              onTap: () => onChanged(o),
              child: ConstrainedBox(constraints: const BoxConstraints(minHeight: 48, minWidth: 80), child: Padding(padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12), child: Text(o, textAlign: TextAlign.center, style: Kit.label.copyWith(color: o == value ? c.onBrand : c.text)))),
            ),
          ),
        ),
    ]);
  }
}

Widget _lead(BuildContext context, String? text) =>
    text == null ? const SizedBox.shrink() : Padding(padding: const EdgeInsets.only(bottom: 16), child: Text(text, style: Kit.body.copyWith(color: Kit.of(context).muted)));

class Ask extends StatelessWidget {
  const Ask({super.key, required this.name, this.title, this.text, required this.fields, required this.button, required this.done});
  final String name, button, done;
  final String? title, text;
  final List<Field> fields;

  @override
  Widget build(BuildContext context) => Block(title: title, child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        _lead(context, text),
        FormBox(fields: fields, button: button, onSend: (v) async => await send(name, v) ? (done, Tone.good) : (words['noform']!, Tone.warn)),
      ]));
}

/// Sign in, sign up and forgotten password. links: keys of the other account screens.
class Login extends StatelessWidget {
  const Login({super.key, required this.mode, this.title, this.text, this.to, required this.links});
  final Account mode;
  final String? title, text, to;
  final Map<Account, String> links;

  @override
  Widget build(BuildContext context) {
    final mail = Field('email', words['mail']!, type: Type.email, required: true);
    final fields = switch (mode) {
      Account.forgot => [mail],
      Account.login => [mail, Field('password', words['pass']!, type: Type.password, required: true, auto: AutofillHints.password)],
      Account.signup => [Field('name', words['name']!, required: true, auto: AutofillHints.name), mail, Field('password', words['newpass']!, type: Type.password, required: true, hint: words['short'], auto: AutofillHints.newPassword)],
    };
    final other = mode == Account.login ? Account.signup : Account.login;
    return Block(title: title, child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _lead(context, text),
      FormBox(
        fields: fields, button: words[switch (mode) { Account.login => 'login', Account.signup => 'signup', Account.forgot => 'reset' }]!,
        below: mode == Account.login && links[Account.forgot] != null ? Padding(padding: const EdgeInsets.only(bottom: 10), child: Align(alignment: AlignmentDirectional.centerStart, child: Button(kind: Kind.plain, label: words['forgot']!, to: links[Account.forgot]))) : null,
        onSend: (v) async {
          final r = await account(mode, v);
          if (r == Answer.wrong) return (words['nopass']!, Tone.bad);
          if (r == Answer.ok && mode == Account.forgot) return (words['resetdone']!, Tone.good);
          if (r == Answer.ok) TextInput.finishAutofillContext();
          if (mode != Account.forgot && context.mounted) {
            if (r == Answer.ok) {
              enter(context, to ?? start);
            } else if (to != null) {
              Timer(const Duration(milliseconds: 900), () { if (context.mounted) enter(context, to!); });
            }
          }
          return r == Answer.preview ? (words['nologin']!, Tone.warn) : null;
        },
      ),
      if (links[other] != null) Padding(padding: const EdgeInsets.only(top: 8), child: Button(kind: Kind.plain, label: words[mode == Account.login ? 'nohave' : mode == Account.signup ? 'have' : 'login']!, onPressed: () => Navigator.of(context).pushReplacement(routeTo(links[other]!)))),
    ]));
  }
}

// ---- pictures, people, settings ---------------------------------------------

class Photo extends StatelessWidget {
  const Photo({super.key, this.image, required this.alt, this.text});
  final String? image, text;
  final String alt;

  @override
  Widget build(BuildContext context) => Block(child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        AspectRatio(aspectRatio: 16 / 9, child: Pic(image: image, alt: alt)),
        if (text != null) Padding(padding: const EdgeInsets.only(top: 8), child: Text(text!, style: Kit.small.copyWith(color: Kit.of(context).muted))),
      ]));
}

class Gallery extends StatelessWidget {
  const Gallery({super.key, this.title, required this.items});
  final String? title;
  final List<Item> items;

  @override
  Widget build(BuildContext context) => Block(title: title, child: GridView.count(crossAxisCount: 2, shrinkWrap: true, physics: const NeverScrollableScrollPhysics(), mainAxisSpacing: 10, crossAxisSpacing: 10, children: [for (final i in items) Pic(image: i.image, alt: i.alt)]));
}

class Quote extends StatelessWidget {
  const Quote({super.key, required this.text, required this.who});
  final String text, who;

  @override
  Widget build(BuildContext context) => Block(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(text, style: Kit.h2), const SizedBox(height: 8), Text(who, style: Kit.body.copyWith(color: Kit.of(context).muted))]));
}

class Plan {
  const Plan({required this.name, required this.price, this.per, this.points = const [], this.button, this.to, this.best = false});
  final String name, price;
  final String? per, button, to;
  final List<String> points;
  final bool best;
}

class Plans extends StatelessWidget {
  const Plans({super.key, this.title, required this.items});
  final String? title;
  final List<Plan> items;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Block(title: title, child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      for (final p in items)
        Padding(padding: const EdgeInsets.only(bottom: 16), child: Panel(best: p.best, line: true, child: Padding(padding: const EdgeInsets.all(24), child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Text(p.name, style: Kit.h3),
          Wrap(crossAxisAlignment: WrapCrossAlignment.end, spacing: 6, children: [Text(p.price, style: Kit.h1), if (p.per != null) Text(p.per!, style: Kit.body.copyWith(color: c.muted))]),
          for (final x in p.points) Padding(padding: const EdgeInsets.only(top: 8), child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [Icon(Icons.check_rounded, size: 22, color: c.good), const SizedBox(width: 8), Expanded(child: Text(x, style: Kit.body))])),
          if (p.button != null) Padding(padding: const EdgeInsets.only(top: 18), child: Button(label: p.button!, to: p.to, kind: p.best ? Kind.main : Kind.line)),
        ])))),
    ]));
  }
}

class Faq extends StatelessWidget {
  const Faq({super.key, this.title, required this.items});
  final String? title;
  final List<(String, String)> items;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Block(title: title, child: Column(children: [
      for (final (q, a) in items)
        ExpansionTile(
          title: Text(q, style: Kit.h3), tilePadding: EdgeInsets.zero, childrenPadding: const EdgeInsets.only(bottom: 16), expandedCrossAxisAlignment: CrossAxisAlignment.start, iconColor: c.link, collapsedIconColor: c.link, textColor: c.text,
          shape: Border(bottom: BorderSide(color: c.line)), collapsedShape: Border(bottom: BorderSide(color: c.line)), children: [Text(a, style: Kit.body.copyWith(color: c.muted))],
        ),
    ]));
  }
}

class Profile extends StatelessWidget {
  const Profile({super.key, required this.name, this.text, this.image, this.alt});
  final String name;
  final String? text, image, alt;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    final first = name.trim().split(RegExp(r'\s+')).take(2).map((x) => x.characters.first.toUpperCase()).join();
    return Block(child: Row(children: [
      SizedBox.square(dimension: 76, child: image != null ? Pic(image: image, alt: alt, radius: 38) : ExcludeSemantics(child: CircleAvatar(backgroundColor: c.brand, child: Text(first, style: Kit.h2.copyWith(color: c.onBrand))))),
      const SizedBox(width: 16),
      Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(name, style: Kit.h2), if (text != null) Text(text!, style: Kit.body.copyWith(color: c.muted))])),
    ]));
  }
}

class Setting {
  const Setting(this.label, {this.to, this.value, this.on, this.icon, this.danger = false});
  final String label;
  final String? to, value;
  final bool? on;
  final IconData? icon;
  final bool danger;
}

class Settings extends StatefulWidget {
  const Settings({super.key, this.title, required this.items});
  final String? title;
  final List<Setting> items;

  @override
  State<Settings> createState() => _SettingsState();
}

class _SettingsState extends State<Settings> {
  late final on = {for (final i in widget.items) if (i.on != null) i.label: i.on!};

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Block(title: widget.title, child: _lines(context, [
      for (final i in widget.items)
        if (i.on != null)
          SwitchListTile(value: on[i.label]!, onChanged: (v) => setState(() => on[i.label] = v), title: Text(i.label, style: Kit.body), secondary: i.icon == null ? null : Icon(i.icon, color: c.link), contentPadding: const EdgeInsets.symmetric(horizontal: 16))
        else
          ListTile(
            onTap: i.to == null ? null : () => go(context, i.to), minTileHeight: 58, contentPadding: const EdgeInsets.symmetric(horizontal: 16),
            leading: i.icon == null ? null : Icon(i.icon, color: i.danger ? c.bad : c.link), title: Text(i.label, style: Kit.body.copyWith(color: i.danger ? c.bad : c.text)),
            trailing: i.value != null ? Text(i.value!, style: Kit.body.copyWith(color: c.muted)) : i.to != null && !i.danger ? Icon(Icons.chevron_right_rounded, color: c.muted) : null,
          ),
    ]));
  }
}

// ---- booking, chat, basket ---------------------------------------------------

class Slots extends StatefulWidget {
  const Slots({super.key, this.title, required this.days, required this.times, this.button, this.to});
  final String? title, button, to;
  final List<String> days, times;

  @override
  State<Slots> createState() => _SlotsState();
}

class _SlotsState extends State<Slots> {
  String day = '', time = '';
  bool miss = false;

  @override
  Widget build(BuildContext context) {
    final ok = day.isNotEmpty && time.isNotEmpty;
    return Block(title: widget.title, child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Text(words['day']!, style: Kit.label), const SizedBox(height: 10),
      Choices(name: words['day']!, options: widget.days, value: day, onChanged: (v) => setState(() => day = v)), const SizedBox(height: 24),
      Text(words['time']!, style: Kit.label), const SizedBox(height: 10),
      Choices(name: words['time']!, options: widget.times, value: time, onChanged: (v) => setState(() => time = v)), const SizedBox(height: 26),
      Button(label: widget.button ?? words['send']!, onPressed: () => ok ? go(context, widget.to) : setState(() => miss = true)),
      if (miss && !ok) Note(words['choose']!, Tone.bad),
    ]));
  }
}

class Message {
  const Message(this.text, {this.me = false, this.time});
  final String text;
  final bool me;
  final String? time;
}

class Chat extends StatefulWidget {
  const Chat({super.key, required this.items, this.placeholder});
  final List<Message> items;
  final String? placeholder;

  @override
  State<Chat> createState() => _ChatState();
}

class _ChatState extends State<Chat> {
  late final all = [...widget.items];
  final box = TextEditingController();

  @override
  void dispose() { box.dispose(); super.dispose(); }

  void add() {
    if (box.text.trim().isEmpty) return;
    setState(() { all.add(Message(box.text.trim(), me: true)); box.clear(); });
  }

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    return Block(child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      for (final m in all)
        Align(
          alignment: m.me ? AlignmentDirectional.centerEnd : AlignmentDirectional.centerStart,
          child: Container(
            margin: EdgeInsetsDirectional.only(bottom: 10, start: m.me ? 56 : 0, end: m.me ? 0 : 56), padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10), decoration: BoxDecoration(color: m.me ? c.brand : c.surface, borderRadius: BorderRadius.circular(Kit.card)),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(m.text, style: Kit.body.copyWith(color: m.me ? c.onBrand : c.text)), if (m.time != null) Text(m.time!, style: Kit.tiny.copyWith(color: m.me ? c.onBrand : c.muted))]),
          ),
        ),
      const SizedBox(height: 8),
      Row(children: [
        Expanded(child: TextField(controller: box, style: Kit.body, textInputAction: TextInputAction.send, onSubmitted: (_) => add(), decoration: InputDecoration(hintText: widget.placeholder ?? words['send']))),
        const SizedBox(width: 8), IconButton(tooltip: words['send'], onPressed: add, icon: const Icon(Icons.send_rounded)),
      ]),
    ]));
  }
}

class Banner_ extends StatelessWidget {
  const Banner_({super.key, required this.text, this.tone = Tone.info, this.button, this.to});
  final String text;
  final Tone tone;
  final String? button, to;

  @override
  Widget build(BuildContext context) {
    final (back, front) = _tone(Kit.of(context), tone);
    return Block(child: Container(
      padding: const EdgeInsets.all(16), decoration: BoxDecoration(color: back, borderRadius: BorderRadius.circular(Kit.card)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(text, style: Kit.body.copyWith(color: front)),
        if (button != null) InkWell(onTap: () => go(context, to), child: Semantics(link: true, child: Padding(padding: const EdgeInsets.only(top: 12, bottom: 8), child: Text(button!, style: Kit.label.copyWith(color: front, decoration: TextDecoration.underline, decorationColor: front))))),
      ]),
    ));
  }
}

class Line {
  const Line(this.title, this.price, {this.qty = 1, this.image, this.alt});
  final String title;
  final num price;
  final int qty;
  final String? image, alt;
}

class Cart extends StatefulWidget {
  const Cart({super.key, required this.items, this.currency = '£', this.button, this.to});
  final List<Line> items;
  final String currency;
  final String? button, to;

  @override
  State<Cart> createState() => _CartState();
}

class _CartState extends State<Cart> {
  late final qty = [for (final i in widget.items) i.qty];
  void step(int n, int by) => setState(() => qty[n] = math.max(0, qty[n] + by));

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    var cents = 0;
    for (final (n, i) in widget.items.indexed) { cents += (i.price * 100).round() * qty[n]; }
    return Block(child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _lines(context, [
        for (final (n, i) in widget.items.indexed)
          Padding(padding: const EdgeInsets.fromLTRB(16, 12, 6, 12), child: Row(children: [
            if (i.image != null) ...[SizedBox.square(dimension: 56, child: Pic(image: i.image, radius: Kit.card * .6)), const SizedBox(width: 14)],
            Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(i.title, style: Kit.h3), Text('${widget.currency}${i.price.toStringAsFixed(2)}', style: Kit.small.copyWith(color: c.muted))])),
            IconButton(tooltip: '${words['less']}: ${i.title}', onPressed: qty[n] == 0 ? null : () => step(n, -1), icon: const Icon(Icons.remove_rounded)),
            SizedBox(width: 22, child: Text('${qty[n]}', textAlign: TextAlign.center, style: Kit.label)),
            IconButton(tooltip: '${words['more']}: ${i.title}', onPressed: () => step(n, 1), icon: const Icon(Icons.add_rounded)),
          ])),
      ]),
      Semantics(liveRegion: true, child: Padding(padding: const EdgeInsets.symmetric(vertical: 24), child: Row(children: [Expanded(child: Text(words['total']!, style: Kit.h2)), Text('${widget.currency}${(cents / 100).toStringAsFixed(2)}', style: Kit.h2)]))),
      if (widget.button != null) Button(label: widget.button!, to: widget.to, enabled: cents > 0),
    ]));
  }
}

class Place extends StatelessWidget {
  const Place({super.key, this.title, required this.address, this.hours = const [], this.phone, this.email, this.map});
  final String address;
  final String? title, phone, email, map;
  final List<String> hours;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    Widget row(IconData icon, String text, [String? to]) => ListTile(leading: Icon(icon, color: c.link), title: Text(text, style: Kit.body.copyWith(color: to == null ? c.text : c.link)), contentPadding: EdgeInsets.zero, onTap: to == null ? null : () => go(context, to));
    return Block(title: title, child: Column(children: [
      row(Icons.location_on_rounded, address, map),
      if (hours.isNotEmpty) row(Icons.schedule_rounded, hours.join('\n')),
      if (phone != null) row(Icons.call_rounded, phone!, 'tel:${phone!.replaceAll(RegExp(r'[^\d+]'), '')}'),
      if (email != null) row(Icons.mail_outline_rounded, email!, 'mailto:$email'),
    ]));
  }
}

enum Now { empty, error, offline, loading, done }

class Show extends StatelessWidget {
  const Show({super.key, required this.kind, required this.title, this.text, this.button, this.to});
  final Now kind;
  final String title;
  final String? text, button, to;

  @override
  Widget build(BuildContext context) {
    final c = Kit.of(context);
    final (icon, color) = switch (kind) { Now.empty => (Icons.search_rounded, c.link), Now.error => (Icons.error_outline_rounded, c.bad), Now.offline => (Icons.wifi_off_rounded, c.link), _ => (Icons.check_rounded, c.good) };
    return Padding(padding: const EdgeInsets.symmetric(vertical: 48), child: Column(children: [
      kind == Now.loading ? SizedBox.square(dimension: 48, child: CircularProgressIndicator(color: c.link, semanticsLabel: words['loading'])) : Icon(icon, size: 56, color: color),
      const SizedBox(height: 16),
      Semantics(header: true, child: Text(title, textAlign: TextAlign.center, style: Kit.h2)),
      if (text != null) Padding(padding: const EdgeInsets.only(top: 8), child: ConstrainedBox(constraints: const BoxConstraints(maxWidth: 320), child: Text(text!, textAlign: TextAlign.center, style: Kit.body.copyWith(color: c.muted)))),
      if (button != null) Padding(padding: const EdgeInsets.only(top: 26), child: SizedBox(width: double.infinity, child: Button(label: button!, to: to))),
    ]));
  }
}
