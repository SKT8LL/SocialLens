import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';
import 'package:flutter_tts/flutter_tts.dart';

import 'api_config.dart';

void main() {
  runApp(const SocialLensApp());
}

class SocialLensApp extends StatelessWidget {
  const SocialLensApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Social-Lens Mobile',
      theme: ThemeData(useMaterial3: true, colorSchemeSeed: Colors.blue),
      home: const HomeScreen(),
    );
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final _textController = TextEditingController();
  final _picker = ImagePicker();
  final _tts = FlutterTts();

  File? _imageFile;
  String? _advice;
  String? _emotion;
  bool _loading = false;
  String? _error;

  Future<void> _pickImage() async {
    final picked = await _picker.pickImage(source: ImageSource.gallery);
    if (picked != null) {
      setState(() => _imageFile = File(picked.path));
    }
  }

  Future<void> _speak(String text) async {
    await _tts.stop();
    await _tts.speak(text);
  }

  Future<void> _analyze() async {
    if (_imageFile == null) {
      setState(() => _error = '이미지를 선택하세요.');
      return;
    }
    setState(() {
      _loading = true;
      _error = null;
      _advice = null;
      _emotion = null;
    });

    try {
      final uri = Uri.parse('${ApiConfig.baseUrl}/v1/analyze-image');
      final req = http.MultipartRequest('POST', uri)
        ..headers['X-API-Key'] = ApiConfig.apiKey
        ..fields['user_text'] = _textController.text
        ..files.add(await http.MultipartFile.fromPath('image', _imageFile!.path));

      final resp = await http.Response.fromStream(await req.send());
      if (resp.statusCode != 200) {
        setState(() => _error = '분석 실패 (${resp.statusCode})');
        return;
      }
      final data = resp.body.isNotEmpty
          ? Map<String, dynamic>.from(jsonDecode(resp.body) as Map<String, dynamic>)
          : <String, dynamic>{};

      setState(() {
        _advice = data['coaching_advice']?.toString();
        _emotion = data['explain']?['primary_emotion']?['label']?.toString();
      });
    } catch (e) {
      setState(() => _error = '에러: $e');
    } finally {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Social-Lens Mobile')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            TextField(
              controller: _textController,
              decoration: const InputDecoration(
                labelText: '상대방의 말을 입력하세요',
                border: OutlineInputBorder(),
              ),
              maxLines: 2,
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                ElevatedButton.icon(
                  onPressed: _pickImage,
                  icon: const Icon(Icons.photo_library),
                  label: const Text('이미지 선택'),
                ),
                const SizedBox(width: 12),
                if (_imageFile != null) const Text('이미지 선택됨') else const Text('이미지 없음'),
              ],
            ),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: FilledButton(
                onPressed: _loading ? null : _analyze,
                child: _loading
                    ? const SizedBox(height: 16, width: 16, child: CircularProgressIndicator(strokeWidth: 2))
                    : const Text('분석하기'),
              ),
            ),
            const SizedBox(height: 16),
            if (_error != null)
              Text(_error!, style: const TextStyle(color: Colors.red)),
            if (_advice != null) ...[
              Text('조언: $_advice'),
              if (_emotion != null) Text('감정: $_emotion'),
              const SizedBox(height: 8),
              ElevatedButton.icon(
                onPressed: () => _advice != null ? _speak(_advice!) : null,
                icon: const Icon(Icons.volume_up),
                label: const Text('TTS로 듣기'),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
