// Made by MASH App and Website Builder. These are your files now: change them freely.
import { Image, type ImageSource } from 'expo-image';
import { router, type Href } from 'expo-router';
import { SymbolView } from 'expo-symbols';
import { useRef, useState, type ReactNode } from 'react';
import {
  ActivityIndicator, Alert, KeyboardAvoidingView, Linking, Platform, Pressable, ScrollView, StyleSheet, Switch, Text, TextInput, useWindowDimensions, View,
  type StyleProp, type TextInputProps, type TextStyle, type ViewStyle,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { symbols, type IconName } from './icons';
import { shape, space, useKit, type as ty } from './theme';
import { account, send, type Values } from '@/data/server';
import { start, tabs } from '@/data/routes';
import { words as w } from '@/data/words';

// ---- moving around -------------------------------------------------------------------
const path = (to: string) => ('/' + to) as Href;

/** Start again with this screen: nothing behind it. For sign in, sign out and finished flows. */
export function enter(to: string) {
  if (router.canDismiss()) router.dismissAll();
  router.replace(path(to));
}

export function go(to?: string) {
  if (!to) return;
  if (/^(https?:\/\/|mailto:|tel:)/.test(to)) Linking.openURL(to).catch(() => Alert.alert(w.fail));
  else if (to === 'back') router.canGoBack() ? router.back() : enter(start);
  else if (to === start) enter(to);
  else if (tabs.includes(to)) router.dismissTo(path(to));
  else router.push(path(to));
}

// ---- small parts ---------------------------------------------------------------------
type Tone = 'text' | 'muted' | 'link' | 'onBrand' | 'onSoft' | 'onAccent' | 'good' | 'warn' | 'bad';

export function T({ as = 'body', tone = 'text', style, children, lines }: { as?: keyof typeof ty; tone?: Tone; style?: StyleProp<TextStyle>; children: ReactNode; lines?: number }) {
  const { c } = useKit();
  const head = as === 'h1' || as === 'h2' || as === 'big';
  return <Text accessibilityRole={head ? 'header' : undefined} numberOfLines={lines} maxFontSizeMultiplier={as === 'h1' || as === 'big' ? 1.5 : 2.2} style={[ty[as], { color: c[tone] }, style]}>{children}</Text>;
}

export function Icon({ name, size = 24, tone = 'text' }: { name: IconName; size?: number; tone?: Tone }) {
  const { c } = useKit();
  return <SymbolView name={symbols[name]} size={size} tintColor={c[tone]} fallback={<View style={{ width: size, height: size }} />} />;
}

export type ButtonProps = { label: string; onPress?: () => void; to?: string; kind?: 'main' | 'soft' | 'plain' | 'line'; icon?: IconName; busy?: boolean; disabled?: boolean };

export function Button({ label, onPress, to, kind = 'main', icon, busy, disabled }: ButtonProps) {
  const { c } = useKit();
  const off = busy || disabled;
  const tone: Tone = off ? 'muted' : kind === 'main' ? 'onBrand' : kind === 'soft' ? 'onSoft' : kind === 'plain' ? 'link' : 'text';
  const back = off ? c.surface : kind === 'main' ? c.brand : kind === 'soft' ? c.soft : 'transparent';
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={label} accessibilityState={{ disabled: !!off, busy: !!busy }} disabled={off} onPress={onPress ?? (() => go(to))}
      style={({ pressed }) => [s.button, { backgroundColor: back, borderRadius: shape.control, borderWidth: kind === 'line' ? Math.max(1, shape.border) : 0, borderColor: c.edge }, kind === 'plain' && { paddingHorizontal: 4 }, pressed && s.pressed]}>
      {busy ? <ActivityIndicator color={c.muted} /> : icon ? <Icon name={icon} size={22} tone={tone} /> : null}
      <T as="label" tone={tone} style={{ textAlign: 'center', flexShrink: 1 }}>{label}</T>
    </Pressable>
  );
}

function IconButton({ name, label, onPress, disabled }: { name: IconName; label: string; onPress: () => void; disabled?: boolean }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={label} disabled={disabled} onPress={onPress} hitSlop={4} style={({ pressed }) => [s.iconButton, (pressed || disabled) && { opacity: 0.45 }]}>
      <Icon name={name} />
    </Pressable>
  );
}

export type Picture = ImageSource | number;

function Pic({ image, alt, icon, style, radius = shape.card }: { image?: Picture; alt?: string; icon?: IconName; style?: StyleProp<ViewStyle>; radius?: number }) {
  const { c } = useKit();
  return (
    <View style={[{ backgroundColor: c.soft, borderRadius: radius, borderCurve: 'continuous', overflow: 'hidden', alignItems: 'center', justifyContent: 'center' }, style]}>
      {image ? <Image source={image} alt={alt ?? ''} accessible={!!alt} accessibilityLabel={alt} contentFit="cover" transition={150} style={StyleSheet.absoluteFill} /> : <Icon name={icon ?? 'image'} size={32} tone="onSoft" />}
    </View>
  );
}

function Block({ title, children, style }: { title?: string; children: ReactNode; style?: StyleProp<ViewStyle> }) {
  return (
    <View style={[s.block, style]}>
      {title ? <T as="h2" style={{ marginBottom: space.m }}>{title}</T> : null}
      {children}
    </View>
  );
}

function Panel({ children, style }: { children: ReactNode; style?: StyleProp<ViewStyle> }) {
  const { c } = useKit();
  return <View style={[{ backgroundColor: c.raised, borderRadius: shape.card, borderCurve: 'continuous', borderWidth: shape.border, borderColor: c.line, overflow: 'hidden' }, style]}>{children}</View>;
}

function Note({ text, tone }: { text: string; tone: 'good' | 'warn' | 'bad' }) {
  const { c } = useKit();
  const back = { good: c.goodSoft, warn: c.warnSoft, bad: c.badSoft }[tone], front = { good: c.onGoodSoft, warn: c.onWarnSoft, bad: c.onBadSoft }[tone];
  return <View accessibilityLiveRegion="polite" accessibilityRole="alert" style={{ backgroundColor: back, borderRadius: shape.control, padding: space.m, marginTop: space.m }}><Text style={[ty.label, { color: front }]}>{text}</Text></View>;
}

// ---- a whole screen ------------------------------------------------------------------
/** big: the title of a tab. Other screens get their title from the navigation bar. */
export function Screen({ title, big, full, children }: { title: string; big?: boolean; full?: boolean; children: ReactNode }) {
  const { c } = useKit();
  const inset = useSafeAreaInsets();
  return (
    <KeyboardAvoidingView style={{ flex: 1, backgroundColor: c.bg }} behavior={Platform.OS === 'ios' ? 'padding' : undefined} keyboardVerticalOffset={big || full ? 0 : 90}>
      <ScrollView keyboardShouldPersistTaps="handled" keyboardDismissMode="interactive"
        contentContainerStyle={[s.screen, { paddingTop: big || full ? inset.top + space.s : space.s, paddingBottom: inset.bottom + space.xl }, full && { flexGrow: 1 }]}>
        {big ? <T as="h1" style={{ marginTop: space.s }}>{title}</T> : null}
        {children}
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

// ---- blocks --------------------------------------------------------------------------
export type Item = { title: string; text?: string; meta?: string; price?: string; tag?: string; icon?: IconName; image?: Picture; alt?: string; to?: string };

export function Hero({ title, text, button, to, button2, to2, image, alt }: { title: string; text?: string; button?: string; to?: string; button2?: string; to2?: string; image?: Picture; alt?: string }) {
  return (
    <View style={{ flexGrow: 1, justifyContent: 'flex-end' }}>
      {image ? <Pic image={image} alt={alt} style={{ flexGrow: 1, minHeight: 250, marginBottom: space.l }} /> : null}
      <T as="big">{title}</T>
      {text ? <T tone="muted" style={{ marginTop: space.s }}>{text}</T> : null}
      <View style={{ gap: space.s, marginTop: space.l }}>
        {button ? <Button label={button} to={to} /> : null}
        {button2 ? <Button label={button2} to={to2} kind="line" /> : null}
      </View>
    </View>
  );
}

export function Words({ title, text }: { title?: string; text: string }) {
  return <Block title={title}>{text.split(/\n\s*\n/).map((p, i) => <T key={i} style={i ? { marginTop: space.m } : undefined}>{p}</T>)}</Block>;
}

export const Action = (p: ButtonProps) => <Block><Button {...p} /></Block>;

const Tag = ({ text, style }: { text: string; style?: StyleProp<ViewStyle> }) => {
  const { c } = useKit();
  return <View style={[{ backgroundColor: c.accent, borderRadius: Math.min(shape.control, 20), paddingHorizontal: 10, paddingVertical: 3, alignSelf: 'flex-start' }, style]}><T as="tiny" tone="onAccent">{text}</T></View>;
};

function useSearch(items: Item[]) {
  const [q, setQ] = useState('');
  const hit = (i: Item) => [i.title, i.text, i.meta, i.tag, i.price].join(' ').toLowerCase().includes(q.trim().toLowerCase());
  return { q, setQ, shown: q.trim() ? items.filter(hit) : items };
}

function Find({ label, q, setQ }: { label: string; q: string; setQ: (v: string) => void }) {
  const { c } = useKit();
  return (
    <View style={[s.input, s.find, { backgroundColor: c.raised, borderColor: c.edge, borderRadius: shape.control }]}>
      <Icon name="search" tone="muted" />
      <TextInput accessibilityLabel={label} placeholder={label} placeholderTextColor={c.muted} value={q} onChangeText={setQ} returnKeyType="search" autoCorrect={false} clearButtonMode="while-editing" style={[ty.body, s.findText, { color: c.text }]} />
    </View>
  );
}

type Many = { title?: string; items: Item[]; search?: string; empty?: string };

/** For more than about 50 rows use FlatList, so the phone only draws what is visible. */
export function Rows({ title, items, search, empty }: Many) {
  const { c } = useKit();
  const f = useSearch(items);
  return (
    <Block title={title}>
      {search ? <Find label={search} q={f.q} setQ={f.setQ} /> : null}
      {f.shown.length ? (
        <Panel>
          {f.shown.map((i, n) => (
            <Pressable key={i.title + n} disabled={!i.to} onPress={() => go(i.to)} accessible accessibilityRole={i.to ? 'button' : undefined}
              accessibilityLabel={[i.title, i.text, i.price, i.meta, i.tag].filter(Boolean).join(', ')} style={({ pressed }) => [s.row, n > 0 && { borderTopWidth: 1, borderTopColor: c.line }, pressed && { backgroundColor: c.surface }]}>
              {i.image ? <Pic image={i.image} style={{ width: 56, height: 56 }} radius={shape.card * 0.6} /> : i.icon ? <Icon name={i.icon} tone="link" /> : null}
              <View style={{ flex: 1 }}>
                <T as="h3">{i.title}</T>
                {i.text ? <T as="small" tone="muted">{i.text}</T> : null}
              </View>
              {i.price || i.meta || i.tag ? <View style={{ alignItems: 'flex-end' }}>{i.price ? <T as="label">{i.price}</T> : null}{i.meta ? <T as="small" tone="muted">{i.meta}</T> : null}{i.tag ? <Tag text={i.tag} /> : null}</View> : null}
              {i.to ? <Icon name="next" size={18} tone="muted" /> : null}
            </Pressable>
          ))}
        </Panel>
      ) : <T tone="muted">{empty ?? w.none}</T>}
    </Block>
  );
}

export function Cards({ title, items, search, empty, look = 'wide' }: Many & { look?: 'wide' | 'tall' | 'row' }) {
  const { width } = useWindowDimensions();
  const f = useSearch(items);
  const room = Math.min(width, MAX) - PAD * 2, across = Math.max(2, Math.floor(room / 220)), one = look === 'row' ? Math.min(228, width * 0.64) : (room - space.m * (across - 1)) / across;
  const cards = f.shown.map((i, n) => (
    <Pressable key={i.title + n} disabled={!i.to} onPress={() => go(i.to)} accessible accessibilityRole={i.to ? 'button' : undefined}
      accessibilityLabel={[i.title, i.text, i.price, i.meta, i.tag].filter(Boolean).join(', ')} style={({ pressed }) => [{ width: one }, pressed && s.pressed]}>
      <Panel style={{ flexGrow: 1 }}>
        <Pic image={i.image} icon={i.icon} radius={0} style={{ width: '100%', aspectRatio: look === 'tall' ? 4 / 5 : 4 / 3 }} />
        {i.tag ? <Tag text={i.tag} style={{ position: 'absolute', top: 10, left: 10 }} /> : null}
        <View style={{ padding: space.m, gap: 2, flexGrow: 1 }}>
          <T as="h3">{i.title}</T>
          {i.text ? <T as="small" tone="muted">{i.text}</T> : null}
          {i.price || i.meta ? <View style={s.low}>{i.price ? <T as="label">{i.price}</T> : null}{i.meta ? <T as="small" tone="muted">{i.meta}</T> : null}</View> : null}
        </View>
      </Panel>
    </Pressable>
  ));
  return (
    <Block title={title}>
      {search ? <Find label={search} q={f.q} setQ={f.setQ} /> : null}
      {!cards.length ? <T tone="muted">{empty ?? w.none}</T>
        : look === 'row' ? <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -PAD }} contentContainerStyle={{ paddingHorizontal: PAD, gap: space.m }}>{cards}</ScrollView>
        : <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: space.m }}>{cards}</View>}
    </Block>
  );
}

export function Steps({ title, items }: { title?: string; items: { title: string; text?: string }[] }) {
  return (
    <Block title={title}>
      <View style={{ gap: space.l }}>{items.map((i, n) => (
        <View key={n} style={{ flexDirection: 'row', gap: space.m }}>
          <T as="h2" tone="link" style={{ minWidth: 22 }}>{n + 1}</T>
          <View style={{ flex: 1 }}><T as="h3">{i.title}</T>{i.text ? <T tone="muted">{i.text}</T> : null}</View>
        </View>))}
      </View>
    </Block>
  );
}

export function Stats({ title, items }: { title?: string; items: { value: string; label: string }[] }) {
  const { c } = useKit();
  return (
    <Block title={title}>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: space.s }}>{items.map((i, n) => (
        <View key={n} accessible accessibilityLabel={`${i.label}: ${i.value}`} style={{ flexGrow: 1, flexBasis: '45%', backgroundColor: c.surface, borderRadius: shape.card, padding: space.m }}>
          <T as="h1">{i.value}</T><T as="small" tone="muted">{i.label}</T>
        </View>))}
      </View>
    </Block>
  );
}

export function Chart({ title, unit = '', items }: { title?: string; unit?: string; items: { label: string; value: number }[] }) {
  const { c } = useKit();
  const top = Math.max(...items.map(i => i.value), 0) || 1;
  const say = (v: number) => `${v}${unit.length > 1 ? ' ' : ''}${unit}`;
  return (
    <Block title={title}>
      <Panel style={{ padding: space.m, flexDirection: 'row', alignItems: 'flex-end', gap: space.s, height: 220 }}>{items.map((i, n) => (
        <View key={n} accessible accessibilityLabel={`${i.label}: ${say(i.value)}`} style={{ flex: 1, alignItems: 'center', gap: 6 }}>
          <T as="tiny">{say(i.value)}</T>
          <View style={{ width: '100%', maxWidth: 56, height: Math.max(3, (Math.max(0, i.value) / top) * 130), backgroundColor: c.link, borderTopLeftRadius: Math.min(8, shape.control), borderTopRightRadius: Math.min(8, shape.control) }} />
          <T as="tiny" tone="muted" lines={1}>{i.label}</T>
        </View>))}
      </Panel>
    </Block>
  );
}

// ---- forms ---------------------------------------------------------------------------
export type Field = { name: string; label: string; type?: 'text' | 'email' | 'tel' | 'number' | 'date' | 'time' | 'password' | 'long' | 'choice' | 'check'; required?: boolean; hint?: string; options?: string[]; auto?: TextInputProps['autoComplete'] };
const KEYS: Partial<Record<NonNullable<Field['type']>, TextInputProps>> = {
  email: { keyboardType: 'email-address', autoCapitalize: 'none', autoCorrect: false, autoComplete: 'email' },
  tel: { keyboardType: 'phone-pad', autoComplete: 'tel' },
  number: { keyboardType: 'decimal-pad' },
  date: { placeholder: 'YYYY-MM-DD', keyboardType: 'numbers-and-punctuation' },
  time: { placeholder: 'HH:MM', keyboardType: 'numbers-and-punctuation' },
};

function wrong(f: Field, v: string) {
  if (f.required && !v.trim()) return f.type === 'check' ? w.tick : w.need;
  if (v && f.type === 'email' && !/^\S+@\S+\.\S+$/.test(v.trim())) return w.email;
  if (v && f.auto === 'new-password' && v.length < 10) return w.short;
  return '';
}

function Form({ fields, button, onSend, children }: { fields: Field[]; button: string; onSend: (v: Values) => Promise<{ text: string; tone: 'good' | 'warn' | 'bad' } | void>; children?: ReactNode }) {
  const { c } = useKit();
  const [v, setV] = useState<Values>({});
  const [bad, setBad] = useState<Values>({});
  const [see, setSee] = useState(false);
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState<{ text: string; tone: 'good' | 'warn' | 'bad' } | null>(null);
  const boxes = useRef<Record<string, { focus: () => void } | null>>({});
  const put = (n: string, x: string) => { setV(o => ({ ...o, [n]: x })); setBad(o => (o[n] ? { ...o, [n]: '' } : o)); };
  const check = (f: Field) => setBad(o => ({ ...o, [f.name]: wrong(f, v[f.name] ?? '') }));
  const submit = async () => {
    const found: Values = Object.fromEntries(fields.map(f => [f.name, wrong(f, v[f.name] ?? '')]));
    setBad(found);
    const first = fields.find(f => found[f.name]);
    if (first) return boxes.current[first.name]?.focus();
    setBusy(true); setNote(null);
    try {
      const r = await onSend(v);
      if (r) { setNote(r); if (r.tone === 'good') setV({}); }
    } catch { setNote({ text: w.fail, tone: 'bad' }); } finally { setBusy(false); }
  };
  return (
    <View>
      {fields.map((f, n) => {
        const err = bad[f.name], val = v[f.name] ?? '', next = fields.slice(n + 1).find(x => x.type !== 'choice' && x.type !== 'check');
        return (
          <View key={f.name} style={{ marginBottom: space.m }}>
            {f.type === 'check' ? (
              <Pressable accessibilityRole="checkbox" accessibilityState={{ checked: !!val }} accessibilityLabel={f.label} onPress={() => put(f.name, val ? '' : 'yes')} style={{ flexDirection: 'row', gap: space.s, alignItems: 'center', minHeight: 48 }}>
                <View style={{ width: 26, height: 26, borderRadius: Math.min(7, shape.control), borderWidth: val ? 0 : 1.5, borderColor: err ? c.bad : c.edge, backgroundColor: val ? c.brand : c.raised, alignItems: 'center', justifyContent: 'center' }}>{val ? <Icon name="check" size={18} tone="onBrand" /> : null}</View>
                <T style={{ flex: 1 }}>{f.label}</T>
              </Pressable>
            ) : (
              <>
                <T as="label" style={{ marginBottom: 6 }}>{f.label}{f.required ? '' : ` (${w.optional})`}</T>
                {f.hint ? <T as="small" tone="muted" style={{ marginBottom: 6 }}>{f.hint}</T> : null}
                {f.type === 'choice' ? <Choices name={f.label} options={f.options ?? []} value={val} onChange={x => put(f.name, x)} /> : (
                  <View style={{ justifyContent: 'center' }}>
                    <TextInput ref={r => { boxes.current[f.name] = r; }} accessibilityLabel={f.label} accessibilityHint={err || undefined} value={val} onChangeText={x => put(f.name, x)} onBlur={() => val && check(f)}
                      placeholderTextColor={c.muted} {...KEYS[f.type ?? 'text']} {...(f.auto ? { autoComplete: f.auto } : null)} secureTextEntry={f.type === 'password' && !see} autoCapitalize={f.type === 'password' || f.type === 'email' ? 'none' : undefined}
                      multiline={f.type === 'long'} returnKeyType={f.type === 'long' ? undefined : next ? 'next' : 'done'} submitBehavior={f.type === 'long' ? 'newline' : next ? 'submit' : 'blurAndSubmit'} onSubmitEditing={f.type === 'long' ? undefined : () => (next ? boxes.current[next.name]?.focus() : submit())}
                      style={[s.input, ty.body, { lineHeight: undefined, color: c.text, backgroundColor: c.raised, borderColor: err ? c.bad : c.edge, borderWidth: err ? 2 : 1, borderRadius: shape.control }, f.type === 'long' && { minHeight: 120, textAlignVertical: 'top', paddingTop: 12 }, f.type === 'password' && { paddingRight: 52 }]} />
                    {f.type === 'password' ? <View style={{ position: 'absolute', right: 4 }}><IconButton name={see ? 'eye-off' : 'eye'} label={w.show} onPress={() => setSee(!see)} /></View> : null}
                  </View>
                )}
              </>
            )}
            {err ? <T as="small" tone="bad" style={{ marginTop: 6 }}>{err}</T> : null}
          </View>
        );
      })}
      {children}
      <Button label={button} onPress={submit} busy={busy} />
      {note ? <Note {...note} /> : null}
    </View>
  );
}

function Choices({ name, options, value, onChange }: { name: string; options: string[]; value: string; onChange: (v: string) => void }) {
  const { c } = useKit();
  return (
    <View accessibilityRole="radiogroup" accessibilityLabel={name} style={{ flexDirection: 'row', flexWrap: 'wrap', gap: space.s }}>{options.map(o => {
      const on = o === value;
      return (
        <Pressable key={o} accessibilityRole="radio" accessibilityState={{ checked: on }} accessibilityLabel={o} onPress={() => onChange(o)}
          style={({ pressed }) => [s.choice, { borderRadius: shape.control, borderColor: on ? c.brand : c.edge, backgroundColor: on ? c.brand : c.raised }, pressed && s.pressed]}>
          <T as="label" tone={on ? 'onBrand' : 'text'}>{o}</T>
        </Pressable>
      );
    })}</View>
  );
}

export function Ask({ name, title, text, fields, button, done }: { name: string; title?: string; text?: string; fields: Field[]; button: string; done: string }) {
  return (
    <Block title={title}>
      {text ? <T tone="muted" style={{ marginBottom: space.m }}>{text}</T> : null}
      <Form fields={fields} button={button} onSend={async v => ((await send(name, v)) ? { text: done, tone: 'good' } : { text: w.noform, tone: 'warn' })} />
    </Block>
  );
}

/** Sign in, sign up and forgotten password. links: keys of the other account screens. */
export function Login({ mode, title, text, to, links }: { mode: 'login' | 'signup' | 'forgot'; title?: string; text?: string; to?: string; links: Partial<Record<'login' | 'signup' | 'forgot', string>> }) {
  const mail: Field = { name: 'email', label: w.mail, type: 'email', required: true };
  const fields: Field[] = mode === 'forgot' ? [mail] : mode === 'login' ? [mail, { name: 'password', label: w.pass, type: 'password', required: true, auto: 'current-password' }]
    : [{ name: 'name', label: w.name, required: true, auto: 'name' }, mail, { name: 'password', label: w.newpass, type: 'password', required: true, hint: w.short, auto: 'new-password' }];
  const other = mode === 'login' ? 'signup' : 'login';
  return (
    <Block title={title}>
      {text ? <T tone="muted" style={{ marginBottom: space.m }}>{text}</T> : null}
      <Form fields={fields} button={mode === 'forgot' ? w.reset : w[mode]} onSend={async v => {
        const r = await account(mode, v);
        if (r === 'preview') { if (to && mode !== 'forgot') setTimeout(() => enter(to), 900); return { text: w.nologin, tone: 'warn' }; }
        if (r === 'wrong') return { text: w.nopass, tone: 'bad' };
        if (mode === 'forgot') return { text: w.resetdone, tone: 'good' };
        enter(to ?? start);
      }}>
        {mode === 'login' && links.forgot ? <View style={{ alignItems: 'flex-start', marginTop: -space.s, marginBottom: space.s }}><Button kind="plain" label={w.forgot} to={links.forgot} /></View> : null}
      </Form>
      {links[other] ? <View style={{ marginTop: space.s }}><Button kind="plain" label={mode === 'login' ? w.nohave : mode === 'signup' ? w.have : w.login} onPress={() => router.replace(path(links[other]!))} /></View> : null}
    </Block>
  );
}

// ---- pictures, people, settings -------------------------------------------------------
export const Photo = ({ image, alt, text }: { image?: Picture; alt: string; text?: string }) => (
  <Block><Pic image={image} alt={alt} style={{ width: '100%', aspectRatio: 16 / 9 }} />{text ? <T as="small" tone="muted" style={{ marginTop: space.s }}>{text}</T> : null}</Block>
);

export const Gallery = ({ title, items }: { title?: string; items: { image?: Picture; alt: string }[] }) => (
  <Block title={title}><View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: space.s }}>{items.map((i, n) => <Pic key={n} {...i} style={{ flexGrow: 1, flexBasis: '45%', aspectRatio: 1 }} />)}</View></Block>
);

export const Quote = ({ text, who }: { text: string; who: string }) => <Block><T as="h2">{text}</T><T tone="muted" style={{ marginTop: space.s }}>{who}</T></Block>;

export function Plans({ title, items }: { title?: string; items: { name: string; price: string; per?: string; points?: string[]; button?: string; to?: string; best?: boolean }[] }) {
  const { c } = useKit();
  return (
    <Block title={title}><View style={{ gap: space.m }}>{items.map((i, n) => (
      <Panel key={n} style={[{ padding: space.l, gap: space.s }, i.best ? { borderWidth: 2, borderColor: c.brand } : { borderWidth: Math.max(1, shape.border) }]}>
        <T as="h3">{i.name}</T>
        <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: 6 }}><T as="h1">{i.price}</T>{i.per ? <T tone="muted">{i.per}</T> : null}</View>
        {i.points?.map(p => <View key={p} style={{ flexDirection: 'row', gap: space.s }}><Icon name="check" size={20} tone="good" /><T style={{ flex: 1 }}>{p}</T></View>)}
        {i.button ? <Button label={i.button} to={i.to} kind={i.best ? 'main' : 'line'} /> : null}
      </Panel>))}
    </View></Block>
  );
}

export function Faq({ title, items }: { title?: string; items: { q: string; a: string }[] }) {
  const { c } = useKit();
  const [open, setOpen] = useState(-1);
  return (
    <Block title={title}>{items.map((i, n) => (
      <View key={n} style={{ borderBottomWidth: 1, borderBottomColor: c.line }}>
        <Pressable accessibilityRole="button" accessibilityState={{ expanded: open === n }} onPress={() => setOpen(open === n ? -1 : n)} style={{ flexDirection: 'row', alignItems: 'center', gap: space.s, minHeight: 56, paddingVertical: space.s }}>
          <T as="h3" style={{ flex: 1 }}>{i.q}</T>
          <View style={open === n && { transform: [{ rotate: '180deg' }] }}><Icon name="down" tone="link" /></View>
        </Pressable>
        {open === n ? <T tone="muted" style={{ paddingBottom: space.m }}>{i.a}</T> : null}
      </View>))}
    </Block>
  );
}

export function Profile({ name, text, image, alt }: { name: string; text?: string; image?: Picture; alt?: string }) {
  const { c } = useKit();
  const first = name.split(/\s+/).slice(0, 2).map(x => x[0]).join('').toUpperCase();
  return (
    <Block style={{ flexDirection: 'row', alignItems: 'center', gap: space.m }}>
      {image ? <Pic image={image} alt={alt} radius={38} style={{ width: 76, height: 76 }} /> : <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants" style={{ width: 76, height: 76, borderRadius: 38, backgroundColor: c.brand, alignItems: 'center', justifyContent: 'center' }}><T as="h2" tone="onBrand">{first}</T></View>}
      <View style={{ flex: 1 }}><T as="h2">{name}</T>{text ? <T tone="muted">{text}</T> : null}</View>
    </Block>
  );
}

export function Settings({ title, items }: { title?: string; items: { label: string; kind?: 'link' | 'switch' | 'value' | 'danger'; to?: string; value?: string | boolean; icon?: IconName }[] }) {
  const { c } = useKit();
  const [on, setOn] = useState<Record<string, boolean>>(Object.fromEntries(items.map(i => [i.label, i.value === true])));
  return (
    <Block title={title}><Panel>{items.map((i, n) => {
      const line = n > 0 && { borderTopWidth: 1, borderTopColor: c.line }, tone: Tone = i.kind === 'danger' ? 'bad' : 'text';
      const lead = i.icon ? <Icon name={i.icon} tone={i.kind === 'danger' ? 'bad' : 'link'} /> : null;
      if (i.kind === 'switch') return <View key={i.label} style={[s.row, line]}>{lead}<T style={{ flex: 1 }}>{i.label}</T><Switch accessibilityLabel={i.label} value={on[i.label]} onValueChange={x => setOn(o => ({ ...o, [i.label]: x }))} trackColor={{ true: c.brand }} /></View>;
      return (
        <Pressable key={i.label} disabled={!i.to} accessibilityRole={i.to ? 'button' : undefined} accessibilityLabel={[i.label, typeof i.value === 'string' ? i.value : ''].filter(Boolean).join(', ')} onPress={() => go(i.to)} style={({ pressed }) => [s.row, line, pressed && { backgroundColor: c.surface }]}>
          {lead}<T tone={tone} style={{ flex: 1 }}>{i.label}</T>{typeof i.value === 'string' ? <T tone="muted">{i.value}</T> : null}{i.to && i.kind !== 'danger' ? <Icon name="next" size={18} tone="muted" /> : null}
        </Pressable>
      );
    })}</Panel></Block>
  );
}

// ---- booking, chat, basket ------------------------------------------------------------
export function Slots({ title, days, times, button, to }: { title?: string; days: string[]; times: string[]; button?: string; to?: string }) {
  const [day, setDay] = useState(''), [time, setTime] = useState(''), [miss, setMiss] = useState(false);
  return (
    <Block title={title}>
      <T as="label" style={{ marginBottom: space.s }}>{w.day}</T><Choices name={w.day} options={days} value={day} onChange={setDay} />
      <T as="label" style={{ marginTop: space.l, marginBottom: space.s }}>{w.time}</T><Choices name={w.time} options={times} value={time} onChange={setTime} />
      <View style={{ marginTop: space.l }}><Button label={button ?? w.send} onPress={() => (day && time ? (setMiss(false), go(to)) : setMiss(true))} /></View>
      {miss && !(day && time) ? <Note text={w.choose} tone="bad" /> : null}
    </Block>
  );
}

export function Chat({ items, placeholder }: { items: { text: string; me?: boolean; time?: string }[]; placeholder?: string }) {
  const { c } = useKit();
  const [all, setAll] = useState(items), [text, setText] = useState('');
  const add = () => { if (text.trim()) { setAll(a => [...a, { text: text.trim(), me: true }]); setText(''); } };
  return (
    <Block>
      <View style={{ gap: space.s }}>{all.map((m, n) => (
        <View key={n} style={{ alignSelf: m.me ? 'flex-end' : 'flex-start', maxWidth: '82%', backgroundColor: m.me ? c.brand : c.surface, borderRadius: shape.card, paddingHorizontal: space.m, paddingVertical: 10 }}>
          <T tone={m.me ? 'onBrand' : 'text'}>{m.text}</T>{m.time ? <T as="tiny" tone={m.me ? 'onBrand' : 'muted'}>{m.time}</T> : null}
        </View>))}
      </View>
      <View style={{ flexDirection: 'row', gap: space.s, marginTop: space.m, alignItems: 'center' }}>
        <TextInput accessibilityLabel={placeholder ?? w.send} placeholder={placeholder} placeholderTextColor={c.muted} value={text} onChangeText={setText} onSubmitEditing={add} returnKeyType="send" style={[s.input, ty.body, { flex: 1, lineHeight: undefined, color: c.text, borderWidth: 1, borderColor: c.edge, backgroundColor: c.raised, borderRadius: shape.control }]} />
        <IconButton name="send" label={w.send} onPress={add} />
      </View>
    </Block>
  );
}

export function Banner({ text, tone = 'info', button, to }: { text: string; tone?: 'info' | 'good' | 'warn'; button?: string; to?: string }) {
  const { c } = useKit();
  const [back, front] = { info: [c.soft, c.onSoft], good: [c.goodSoft, c.onGoodSoft], warn: [c.warnSoft, c.onWarnSoft] }[tone];
  const say = <Text style={[ty.body, { color: front }]}>{text}</Text>;
  return (
    <Block style={{ backgroundColor: back, borderRadius: shape.card, padding: space.m, gap: 2 }}>
      {say}
      {button ? <Pressable accessibilityRole="link" onPress={() => go(to)} style={{ minHeight: 44, justifyContent: 'center', alignSelf: 'flex-start' }}><Text style={[ty.label, { color: front, textDecorationLine: 'underline' }]}>{button}</Text></Pressable> : null}
    </Block>
  );
}

export function Cart({ items, currency = '£', button, to }: { items: { title: string; price: number; qty?: number; image?: Picture; alt?: string }[]; currency?: string; button?: string; to?: string }) {
  const { c } = useKit();
  const [qty, setQty] = useState(items.map(i => i.qty ?? 1));
  const cents = items.reduce((t, i, n) => t + Math.round(i.price * 100) * qty[n], 0);
  const step = (n: number, by: number) => setQty(q => q.map((x, k) => (k === n ? Math.max(0, x + by) : x)));
  return (
    <Block>
      <Panel>{items.map((i, n) => (
        <View key={n} style={[s.row, n > 0 && { borderTopWidth: 1, borderTopColor: c.line }]}>
          {i.image ? <Pic image={i.image} style={{ width: 56, height: 56 }} radius={shape.card * 0.6} /> : null}
          <View style={{ flex: 1 }}><T as="h3">{i.title}</T><T as="small" tone="muted">{currency + i.price.toFixed(2)}</T></View>
          <IconButton name="minus" label={`${w.less}: ${i.title}`} onPress={() => step(n, -1)} disabled={!qty[n]} />
          <T as="label" style={{ minWidth: 22, textAlign: 'center' }}>{qty[n]}</T>
          <IconButton name="plus" label={`${w.more}: ${i.title}`} onPress={() => step(n, 1)} />
        </View>))}
      </Panel>
      <View accessible accessibilityLiveRegion="polite" style={{ flexDirection: 'row', justifyContent: 'space-between', paddingVertical: space.l }}><T as="h2">{w.total}</T><T as="h2">{currency + (cents / 100).toFixed(2)}</T></View>
      {button ? <Button label={button} to={to} disabled={!cents} /> : null}
    </Block>
  );
}

export function Place({ title, address, hours, phone, email, map }: { title?: string; address: string; hours?: string[]; phone?: string; email?: string; map?: string }) {
  const row = (icon: IconName, text: string, to?: string) => (
    <Pressable key={icon} disabled={!to} accessibilityRole={to ? 'link' : undefined} onPress={() => go(to)} style={{ flexDirection: 'row', gap: space.m, minHeight: 48, alignItems: 'center' }}><Icon name={icon} tone="link" /><T tone={to ? 'link' : 'text'} style={{ flex: 1 }}>{text}</T></Pressable>
  );
  return <Block title={title}>{row('pin', address, map)}{hours?.length ? row('clock', hours.join('\n')) : null}{phone ? row('phone', phone, 'tel:' + phone.replace(/[^\d+]/g, '')) : null}{email ? row('mail', email, 'mailto:' + email) : null}</Block>;
}

export function Show({ kind, title, text, button, to }: { kind: 'empty' | 'error' | 'offline' | 'loading' | 'done'; title: string; text?: string; button?: string; to?: string }) {
  const { c } = useKit();
  const icon = ({ empty: 'search', error: 'error', offline: 'offline', done: 'check' } as const)[kind as 'empty'];
  return (
    <Block style={{ alignItems: 'center', paddingVertical: space.xl }}>
      {kind === 'loading' ? <ActivityIndicator size="large" color={c.link} /> : <Icon name={icon} size={56} tone={kind === 'error' ? 'bad' : kind === 'done' ? 'good' : 'link'} />}
      <T as="h2" style={{ textAlign: 'center', marginTop: space.m }}>{title}</T>
      {text ? <T tone="muted" style={{ textAlign: 'center', marginTop: space.s, maxWidth: 320 }}>{text}</T> : null}
      {button ? <View style={{ alignSelf: 'stretch', marginTop: space.l }}><Button label={button} to={to} /></View> : null}
    </Block>
  );
}

const PAD = 20, MAX = 760;
const s = StyleSheet.create({
  screen: { paddingHorizontal: PAD, width: '100%', maxWidth: MAX, alignSelf: 'center' },
  block: { marginTop: space.l },
  button: { minHeight: 50, paddingHorizontal: 20, paddingVertical: 12, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8, borderCurve: 'continuous' },
  pressed: { transform: [{ scale: 0.97 }] },
  iconButton: { width: 44, height: 44, alignItems: 'center', justifyContent: 'center' },
  input: { minHeight: 50, paddingHorizontal: 14, paddingVertical: 10, borderCurve: 'continuous' },
  find: { flexDirection: 'row', alignItems: 'center', gap: 10, borderWidth: 1, marginBottom: space.m, paddingVertical: 0 },
  findText: { flex: 1, minHeight: 48, lineHeight: undefined },
  row: { flexDirection: 'row', alignItems: 'center', gap: 14, minHeight: 58, paddingHorizontal: 16, paddingVertical: 12 },
  low: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline', gap: 8, marginTop: 'auto', paddingTop: 6 },
  choice: { minHeight: 48, minWidth: 80, paddingHorizontal: 16, borderWidth: 1, alignItems: 'center', justifyContent: 'center', borderCurve: 'continuous' },
});
