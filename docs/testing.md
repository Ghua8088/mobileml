# How to Test MML Models on Android & iOS

This guide walks you through running your integrated MML models on Android and iOS devices or emulators using `mml add`.

---

## 1. Native Android Project (`projects/android_app`)

### Step 1: Integrate Model via CLI
```bash
mml add iris_pipeline.mml --project-dir projects/android_app
```
`mml` installs `IrisPipeline.java` directly into `app/src/main/java/com/mml/generated/IrisPipeline.java`.

### Step 2: Call Model in `MainActivity.kt` / `MainActivity.java`
Inside your `MainActivity` onCreate method:

```kotlin
package com.example.dummyapp

import android.os.Bundle
import android.util.Log
import androidx.appcompat.app.AppCompatActivity
import com.mml.generated.IrisPipeline

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // Run MML Model Prediction (100% on-device CPU, zero cloud latency)
        val sampleInput = doubleArrayOf(5.1, 3.5, 1.4, 0.2)
        val scores = IrisPipeline.score(sampleInput)

        Log.d("MML_TEST", "Iris Prediction Scores: ${scores.contentToString()}")
    }
}
```

### Step 3: Run on Emulator/Device
1. Launch an Android Virtual Device (AVD) or connect a physical phone.
2. Click **Run 'app'** (`Shift + F10`) in Android Studio.
3. Open **Logcat** in Android Studio and filter by `MML_TEST`:
   ```text
   D/MML_TEST: Iris Prediction Scores: [1.0, 0.0, 0.0]
   ```

---

## 2. React Native App (`projects/react_native_app`)

### Step 1: Automated Integration via CLI
```bash
mml add iris_pipeline.mml --project-dir projects/react_native_app
```

`mml` automatically:
1. Generates `IrisPipelineModule.java` and `MMLPackage.java`.
2. Registers `MMLPackage` in `MainApplication.kt` (RN 0.73+) or `MainApplication.java`.
3. Creates TypeScript helper `src/mml/IrisPipeline.ts`.

### Step 2: Call in `App.tsx`
```typescript
import React, { useEffect } from 'react';
import { Text, View } from 'react-native';
import { predictIrisPipeline } from './src/mml/IrisPipeline';

export default function App() {
  useEffect(() => {
    predictIrisPipeline([5.1, 3.5, 1.4, 0.2]).then(scores => {
      console.log('React Native Iris Scores:', scores);
    });
  }, []);

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <Text>MML React Native Model Test</Text>
    </View>
  );
}
```

### Step 3: Run on Android
```bash
cd projects/react_native_app
npx react-native run-android
```

---

## 3. Flutter App (`projects/flutter_app`)

### Step 1: Automated Integration via CLI
```bash
mml add iris_pipeline.mml --project-dir projects/flutter_app
```

`mml` automatically:
1. Patches `MainActivity.kt` with Flutter `MethodChannel("com.mml/irispipeline")`.
2. Generates Dart client library `lib/mml/irispipeline.dart`.

### Step 2: Call in Flutter `main.dart`
```dart
import 'package:flutter/material.dart';
import 'package:dummy_flutter_app/mml/irispipeline.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  List<double> scores = await IrisPipeline.predict([5.1, 3.5, 1.4, 0.2]);
  print('Flutter Iris Scores: $scores');
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return const MaterialApp(
      home: Scaffold(body: Center(child: Text('MML Flutter Test'))),
    );
  }
}
```

### Step 3: Run on Android
```bash
cd projects/flutter_app
flutter run
```
