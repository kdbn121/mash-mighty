// The only file that talks to your server. Made by MASH App and Website Builder.
// Never put a secret key in an app: everybody can read it out of the download.
import 'dart:convert';

import 'package:http/http.dart' as http;

const String forms = __FORMS__;
const String login = __LOGIN__;

enum Account { login, signup, forgot }

enum Answer { ok, wrong, preview }

Future<http.Response> _post(String url, Map<String, String> body) =>
    http.post(Uri.parse(url), headers: const {'Content-Type': 'application/json', 'Accept': 'application/json'}, body: jsonEncode(body)).timeout(const Duration(seconds: 15));

/// false: no server is connected yet. Throws when sending fails.
Future<bool> send(String form, Map<String, String> v) async {
  if (forms.isEmpty) return false;
  final r = await _post(forms, {...v, 'form': form});
  if (r.statusCode >= 300) throw Exception('${r.statusCode}');
  return true;
}

/// Your server answers POST /login and /signup with {"token": "..."} and POST /forgot with 200 for every address.
/// To stay signed in after a restart add the package flutter_secure_storage and save the token there.
String token = '';

Future<Answer> account(Account mode, Map<String, String> v) async {
  if (login.isEmpty) return Answer.preview;
  final r = await _post('$login/${mode.name}', v);
  if (mode == Account.login && (r.statusCode == 401 || r.statusCode == 403)) return Answer.wrong;
  if (r.statusCode >= 300) throw Exception('${r.statusCode}');
  if (mode != Account.forgot) token = '${(jsonDecode(r.body) as Map<String, dynamic>)['token'] ?? ''}';
  return Answer.ok;
}
