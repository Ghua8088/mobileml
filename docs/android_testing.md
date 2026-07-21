# How to Test MML Models on an Android Emulator or Device

This guide walks you through running your integrated MML models on a real Android device or emulator.

---

## 1. Native Android Project (`projects/android_app`)

### Step 1: Open in Android Studio
1. Launch **Android Studio**.
2. Select **Open** and choose `projects/android_app`.

### Step 2: Call the Model in `MainActivity.kt` / `MainActivity.java`
Inside your `MainActivity` onCreate method:

```kotlin
package com.example.dummyapp

import android.os.Bundle
import android.util.Log
import androidx.appcompat.app.AppCompatActivity
import com.mml.generated.IrisClassifier

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // Run MML Model Prediction
        val sampleInput = doubleArrayOf(5.1, 3.5, 1.4, 0.2) // Setosa sample
        val scores = IrisClassifier.score(sampleInput)

        Log.d("MML_TEST", "Iris Prediction Scores: ${scores.contentToString()}")
    }
}
```

### Step 3: Run on Emulator/Device
1. Start an Android Virtual Device (AVD) or connect a phone via USB Debugging.
2. Click **Run 'app'** (Green play button `Shift + F10`).
3. Open the **Logcat** tab in Android Studio and filter by `MML_TEST`. You will see:
   ```text
   D/MML_TEST: Iris Prediction Scores: [1.0, 0.0, 0.0]
   ```

---

## 2. React Native App (`projects/react_native_app`)

### Step 1: Add Native Module Bridge in Android Project
Create `IrisModule.java` inside `android/app/src/main/java/com/mml/generated/IrisModule.java`:

```java
package com.mml.generated;

import com.facebook.react.bridge.ReactApplicationContext;
import com.facebook.react.bridge.ReactContextBaseJavaModule;
import com.facebook.react.bridge.ReactMethod;
import com.facebook.react.bridge.Promise;
import com.facebook.react.bridge.WritableArray;
import com.facebook.react.bridge.Arguments;
import com.facebook.react.bridge.ReadableArray;

public class IrisModule extends ReactContextBaseJavaModule {
    public IrisModule(ReactApplicationContext reactContext) {
        super(reactContext);
    }

    @Override
    public String getName() {
        return "IrisClassifierModule";
    }

    @ReactMethod
    public void predict(ReadableArray features, Promise promise) {
        try {
            double[] input = new double[features.size()];
            for (int i = 0; i < features.size(); i++) {
                input[i] = features.getDouble(i);
            }
            double[] scores = IrisClassifier.score(input);
            WritableArray result = Arguments.createArray();
            for (double score : scores) {
                result.pushDouble(score);
            }
            promise.resolve(result);
        } catch (Exception e) {
            promise.reject("MML_ERROR", e.getMessage());
        }
    }
}
```

### Step 2: Call in `App.tsx`
```typescript
import React, { useEffect } from 'react';
import { Text, View } from 'react-native';
import { predictIrisClassifier } from './src/mml/IrisClassifier';

export default function App() {
  useEffect(() => {
    predictIrisClassifier([5.1, 3.5, 1.4, 0.2]).then(scores => {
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

### Step 1: Register MethodChannel in `MainActivity.kt`
In `android/app/src/main/java/com/dummyflutter/MainActivity.kt`:

```kotlin
package com.dummyflutter

import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import com.mml.generated.IrisClassifier

class MainActivity: FlutterActivity() {
    private val CHANNEL = "com.mml/irisclassifier"

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, CHANNEL).setMethodCallHandler { call, result ->
            if (call.method == "predict") {
                val features = call.argument<List<Double>>("features")
                if (features != null) {
                    val scores = IrisClassifier.score(features.toDoubleArray())
                    result.success(scores.toList())
                } else {
                    result.error("INVALID_INPUT", "Features array is null", null)
                }
            } else {
                result.notImplemented()
            }
        }
    }
}
```

### Step 2: Call in Flutter `main.dart`
```dart
import 'package:flutter/material.dart';
import 'package:dummy_flutter_app/mml/irisclassifier.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  List<double> scores = await IrisClassifier.predict([5.1, 3.5, 1.4, 0.2]);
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
