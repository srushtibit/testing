# 🎓 Training Guide - Emergent Language Development

## 🚀 Quick Start Training

### **1. Basic Language Training (Recommended First)**
```bash
# See agents create their first words
python3 demonstrate_emergent_language.py
```
**Result**: Agents create words like 'loka', 'dana', 'yufan'

### **2. Protocol Training with Language Development**
```bash
# Train communication protocols + language
python3 train_protocols.py
# Choose option 1, enter: 50
```
**Result**: Develops both routing protocols AND vocabulary

### **3. Advanced Language Training**
```bash
# Intensive language development
python3 advanced_language_training.py
# Choose option 1, enter: 200
```
**Result**: Rich vocabulary with 20+ words and symbols

## 🎯 Training Options Explained

### **Option 1: Quick Demo Training**
```bash
python3 demonstrate_emergent_language.py
```
- **Duration**: 2 minutes
- **Sessions**: 8 pre-defined scenarios
- **Result**: 5-10 words, 1-2 symbols
- **Best for**: First-time users, seeing how it works

### **Option 2: Protocol Training**
```bash
python3 train_protocols.py
```
- **Duration**: 5-15 minutes (depending on sessions)
- **Sessions**: User-defined (20-200)
- **Result**: Communication protocols + vocabulary
- **Best for**: Balanced training of all systems

### **Option 3: Advanced Language Training**
```bash
python3 advanced_language_training.py
```
- **Duration**: 10-30 minutes
- **Sessions**: 50-500
- **Result**: Extensive vocabulary development
- **Best for**: Maximum language development

### **Option 4: Interactive Training**
```bash
python3 advanced_language_training.py
# Choose option 4
```
- **Duration**: User-controlled
- **Sessions**: Manual input
- **Result**: Custom vocabulary for your scenarios
- **Best for**: Specific domain training

## 📊 What Happens During Training

### **Phase 1: Concept Recognition**
```
Session 1-5: Agents encounter concepts repeatedly
- "computer" appears 3 times → tracked
- "frustrated" appears 3 times → tracked
- "IT" appears 5 times → ready for word creation
```

### **Phase 2: Word Creation**
```
Session 6-10: Frequent concepts get words
- category:IT → 'loka' (new word created)
- urgency:high → 'dana' (new word created)
- emotion:frustrated → 'dafu' (new word created)
```

### **Phase 3: Symbol Development**
```
Session 11-20: Very frequent concepts get symbols
- category:IT (used 10+ times) → 'C1' (symbol created)
- urgency:critical → '#42' (symbol created)
```

### **Phase 4: Language Usage**
```
Session 21+: Agents use developed language
Original: "User reports computer startup failure with frustrated emotion"
Emergent: "[loka] [dana] [dafu] [yufan] {C1}"
Translation: "IT high-priority frustrated computer IT-category"
```

## 🔧 Training Parameters

### **Frequency Thresholds (Adjustable)**
```python
# In src/language/emergent_language.py
self.min_concept_frequency = 3  # Create word after 3 uses
self.compression_threshold = 5  # Compress phrase after 5 uses
```

### **Success Score Requirements**
```python
# Only successful communications contribute to language
success_score >= 7.0  # For vocabulary development
success_score >= 8.0  # For symbol creation
```

## 📈 Training Progression

### **Beginner Training (20 sessions)**
- **Expected**: 3-5 words, 0-1 symbols
- **Time**: 3-5 minutes
- **Command**: `echo -e "1\n20" | python3 train_protocols.py`

### **Intermediate Training (100 sessions)**
- **Expected**: 10-15 words, 2-3 symbols
- **Time**: 10-15 minutes
- **Command**: `echo -e "1\n100" | python3 train_protocols.py`

### **Advanced Training (500 sessions)**
- **Expected**: 25-40 words, 5-8 symbols, compression patterns
- **Time**: 20-30 minutes
- **Command**: `echo -e "1\n500" | python3 advanced_language_training.py`

## 🎯 Domain-Specific Training

### **IT-Focused Training**
```bash
python3 advanced_language_training.py
# Choose option 3, enter: IT
```
**Result**: IT-specific vocabulary (techi, neti, softi, etc.)

### **Security-Focused Training**
```bash
python3 advanced_language_training.py
# Choose option 3, enter: Security
```
**Result**: Security vocabulary (secu, brech, malwa, etc.)

### **HR-Focused Training**
```bash
python3 advanced_language_training.py
# Choose option 3, enter: HR
```
**Result**: HR vocabulary (bene, vaca, poli, etc.)

## 🔍 Monitor Training Progress

### **Check Language Development**
```bash
# View created vocabulary
cat knowledge_base/language/vocabulary.json

# Check language statistics
python3 -c "
from src.language.emergent_language import EmergentLanguage
lang = EmergentLanguage()
stats = lang.get_language_statistics()
print(f'Words: {stats[\"vocabulary_size\"]}')
print(f'Symbols: {stats[\"symbol_count\"]}')
print(f'Vocabulary: {stats[\"sample_vocabulary\"]}')
"
```

### **Watch Language Evolve**
```bash
# Run training and watch vocabulary grow
for i in {1..5}; do
    echo "=== Training Round $i ==="
    echo -e "1\n20" | python3 train_protocols.py
    python3 -c "
from src.language.emergent_language import EmergentLanguage
lang = EmergentLanguage()
stats = lang.get_language_statistics()
print(f'Round $i: {stats[\"vocabulary_size\"]} words, {stats[\"symbol_count\"]} symbols')
"
done
```

## 🎉 Training Results

### **After 50 Sessions**
```
📊 Language Development Results:
   • Total words created: 8
   • Total symbols created: 2
   • Sample vocabulary: {'loka': 'category:IT', 'dana': 'urgency:high'}
   • Most used words: {'loka': 12, 'dana': 8}
```

### **After 200 Sessions**
```
📊 Language Development Results:
   • Total words created: 25
   • Total symbols created: 6
   • Compression patterns: 3
   • Language evolution events: 31
```

## 🔄 Continuous Training

### **Daily Training Routine**
```bash
# Add to cron job or run daily
echo -e "1\n50" | python3 train_protocols.py
```

### **Weekly Intensive Training**
```bash
# Weekly vocabulary expansion
python3 advanced_language_training.py
# Choose option 1, enter: 200
```

## 🎯 Training Tips

### **For Maximum Language Development:**
1. **Use diverse scenarios** - mix IT, HR, Security, Payroll
2. **Vary urgency levels** - critical, high, medium, low
3. **Include different emotions** - frustrated, worried, neutral, urgent
4. **Run longer sessions** - 100+ sessions for rich vocabulary
5. **Train regularly** - daily small sessions better than one large session

### **For Domain-Specific Language:**
1. **Focus on one domain** - use specialized training
2. **Use domain terminology** - include technical terms
3. **Vary complexity levels** - simple to complex issues
4. **Include domain emotions** - security worry, IT frustration, HR confusion

## 🚀 Start Training Now!

**Recommended first training:**
```bash
# See language emerge in real-time
python3 demonstrate_emergent_language.py
```

**Then run intensive training:**
```bash
# Develop rich vocabulary
python3 advanced_language_training.py
# Choose option 1, enter: 100
```

**Your agents will develop their own language! 🧠✨**
