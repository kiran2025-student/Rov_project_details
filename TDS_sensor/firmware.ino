/*
project: Under water ROV
Sensor: SEN0244 TDS snesor
Auther: Javvadi usha kiran

Purpose: To read the analog value from the sensor and convert them into the PPM value. 
Error percentage: +/- 100 PPM at 25degree centegrate.
Refrence: taken the refrence of the library function.

Note: No filter is applied or no comparision is done with the acuatual code still have to be vrified with the acutual value and add the 
filter or error correction function so that the TDS output value will be more efficent.
*/

#define TDS_pin A1

const float ADC_REF = 5.3;
const float ADC_resoultion = 1024;

//adc value converstion into the digtal voltage value.
//the below is the block the container for the ADC_to_votage conversion.
float ADC_to_voltage(int adcValue){
  float voltage;

  voltage = (adcValue *ADC_REF)/ ADC_resoulution;

  return voltage;
}

//the below block of code refref to the caluculation of the EC value and tempreture consumption and finally TDS value from the EC and the tempreture 
//value so this is hole mathmaticall caluclation

float Calculate_TDS(float voltage, float temperature)
{
    // Step 1: Calculate EC
    float ecValue = (133.42 * voltage * voltage * voltage)
                  - (255.86 * voltage * voltage)
                  + (857.39 * voltage);

    // Step 2: Temperature compensation
    float ecValue25 = ecValue /
                      (1.0 + 0.02 * (temperature - 25.0));

    // Step 3: Calculate TDS
    float tdsValue = ecValue25 * 0.5;

    return tdsValue;
}


void setup(){
  Serial.begin(9600);
  pinMode(TDS_pin, INPUT);
  Serial.println("sensor test code started");
}


void loop(){
    int adcValue = analogRead(TDS_pin);

     float sensorVoltage =ADC_to_voltage(int adcValue)

     float temperature = 25.0;
     float tdsValue = Calculate_TDS(sensorVoltage, temperature);

    Serial.println("sensor voltage");
    Serial.print(sensorVoltage);
    Serial.print("TDS: ");
    Serial.print(tdsValue, 2);

    delay(100);

